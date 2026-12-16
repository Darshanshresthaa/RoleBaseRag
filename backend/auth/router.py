

from typing import Literal

import psycopg
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr


from fastapi import Depends

# Depends() is FastAPI's dependency injection system.

# Its job is to tell FastAPI:
# Before executing this endpoint or function, execute the required dependency and provide its result.

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials


# from fastapi.security import HTTPAuthorizationCredentials
# its job is to represent the credentials received from the HTTP Authorization header.



# HTTPBearer?

# It tells FastAPI to expect a Bearer token in the Authorization header.



# HTTP REQUEST
#      |
#      v
# Authorization Header
#      |
#      v
# Bearer + JWT
#      |
#      v
# HTTPBearer()
#      |
#      v
# Extracts scheme + credentials
#      |
#      v
# Depends(security)
#      |
#      v
# Injects result into credentials
#      |
#      v
# HTTPAuthorizationCredentials (Format contain schema and credentials)
# credentials.scheme
# credentials.credentials
#      |
#      v
# jwt.decode()
#      |
#      v
# JWT Verification
from backend.database import get_db_connection

# implement jwt
from backend.auth.token import create_access_token, decode_access_token


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


class RegisterRequest(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    gender: Literal["M", "F", "O"]   # database only accepts M, F or O


@router.post("/register")
def register_user(user: RegisterRequest):

    if len(user.password) < 6:
        raise HTTPException(
            status_code=400,
            detail="Password must be at least 6 characters"
        )

    conn = get_db_connection()

    try:

        with conn.cursor() as cursor:

            query = """
                INSERT INTO users
                (full_name, gender, email, password_hash)
                VALUES (%s, %s, %s, %s)
                RETURNING user_id, full_name, email, gender;
            """

            cursor.execute(
                query,
                (
                    user.full_name.strip(),
                    user.gender,
                    user.email,
                    user.passwordr
                )
            )

            new_user = cursor.fetchone()

        conn.commit()

        return {
            "message": "User registered successfully",
            "user": {
                "user_id": new_user[0],
                "full_name": new_user[1],
                "email": new_user[2],
                "gender": new_user[3]
            }
        }

    except psycopg.errors.UniqueViolation:

        conn.rollback()

        raise HTTPException(
            status_code=409,
            detail="This email is already registered"
        )

    except Exception as e:

        conn.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Could not register user: {e}"
        )

    finally:
        conn.close()


# ---------------------------------------------------------
# Login
# ---------------------------------------------------------

class LoginRequest(BaseModel):
    email: EmailStr

    password: str


@router.post("/login")
def login_user(user: LoginRequest):

    conn = get_db_connection()

    try:
        with conn.cursor() as cursor:

            # Find the user by email only.
            # The password is checked in Python, because it is saved as a hash.
            query = """
                SELECT user_id, full_name, email, gender, password_hash, is_active
                FROM users
                WHERE email = %s;
            """

            cursor.execute(query, (user.email,))

            existing_user = cursor.fetchone()

        # Generate JWT
        access_token = create_access_token(
            user_id=existing_user[0]  # index 0 has user id
        )

        # decoded token (just for learning/testing)
        # decoded_token = decode_access_token(access_token)

        return {
            "message": "Login successful",
            "access_token": access_token,
            # "decoded_token": decoded_token,
            "token_type": "bearer",
            "user": {
                "user_id": existing_user[0],
                "full_name": existing_user[1],
                "email": existing_user[2],
                "gender": existing_user[3]
            }
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Could not login user: {e}"
        )

    finally:
        conn.close()


# ---------------------------------------------------------
# Current user (protected route)
# ---------------------------------------------------------


def get_user_role(user_id:int):

    conn = get_db_connection()

    try:
        with conn.cursor() as cursor:
            query = """
             
             SELECT r.role_name FROM user_roles AS ur
              
              JOIN roles AS r ON ur.role_id = r.role_id 
              
              WHERE ur.user_id = %s; """

            cursor.execute(query,(user_id,))

            results = cursor.fetchall()

            result = []

            for r in results:
                result.append(r[0])

            return result
            

    except Exception as ex:
        print("Error extracting user roles ")




    
security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    token = credentials.credentials  # extract actual token from the credentials object

    payload = decode_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    # Check first, convert after (int(None) would crash)
    user_id = payload.get("sub")

    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token payload"
        )

    user_id = int(user_id)

    

    conn = get_db_connection()

    try:
        with conn.cursor() as cursor:
            query = """
                SELECT user_id, full_name, email, gender, is_active
                FROM users
                WHERE user_id = %s;
            """

            cursor.execute(query, (user_id,))

            current_user = cursor.fetchone()

        if current_user is None or not current_user[4]:
            raise HTTPException(
                status_code=401,
                detail="User not found or inactive"
            )

        user_role = get_user_role(user_id)        
        return {
            "user_id": current_user[0],
            "full_name": current_user[1],
            "email": current_user[2],
            "gender": current_user[3],
            'user_role':user_role
        }

    finally:
        conn.close()



@router.get("/me")
def get_me(current_user: dict = Depends(get_current_user)):

    return {
        "message": "Current user retrieved successfully",
        "user": current_user
    }



# ---------------------------------------------

#   MAin Concept for RBAC

# -------------------------------------------

def require_role(required_roles: list[str]):

    def role_checker(
        current_user: dict = Depends(get_current_user)
    ):

        has_permission = False

        for role in required_roles:

            if role in current_user["user_role"]:
                has_permission = True
                break

        if not has_permission:
            raise HTTPException(
                status_code=403,
                detail="You don't have permission to access this resource"
            )

        return current_user

    return role_checker

# now testing for testiong creating admin only endpoint

@router.get('/admin-dashboard')

def get_admin_dashboard(
    current_user:dict = Depends(require_role(['Admin']))
):

    return{
        'message':'welcome to Admin DashBoard',
        'user':current_user
    }

@router.get('/finance-dashboard')
def get_finance_dasgboard(current_user:dict = Depends(require_role(['Admin','Facilities']))):

    return{
        'message':"This is Finance DashBoard allowed to only Admin and Facilities",
        'user':current_user
    }




class AssignRoleRequest(BaseModel):
    user_id:int
    role_id:int


@router.post("/admin/assign-role")
def assign_roles(
    data: AssignRoleRequest,
    current_user: dict = Depends(require_role(["Admin"]))
):

    conn = get_db_connection()

    try:
        with conn.cursor() as cursor:


            user_validate = """ SELECT 1 FROM users WHERE user_id = %s"""

            cursor.execute(user_validate,(data.user_id))

            user_id = cursor.fetchone()

            if user_id is None:
                raise HTTPException(
                    status_code=404,
                    detail='User id Not found'
                )
            query_validate_role = """ SELECT 1 FROM roles WHERE role_id = %s"""

            cursor.execute(query_validate_role,(data.role_id))
            
            role_id = cursor.fetchone()
            
            if role_id is None:
                raise HTTPException(
                    status_code=404,
                    detail='role_id Not found'
                            )

            query = """
                INSERT INTO user_roles (user_id, role_id)
                VALUES (%s, %s)
                ON CONFLICT(user_id,role_id)
                DO NOTHING
                RETURNING user_id, role_id;
            """

            cursor.execute(
                query,
                (data.user_id, data.role_id)
            )

            assigned_role = cursor.fetchone()

            if assign_roles is None:
                raise HTTPException(
                    status_code=409,
                    detail='uSER ALREADY EXIST'
                )

        conn.commit()

        return {
            "message": "Role assigned successfully",
            "assigned_role": {
                "user_id": assigned_role[0],
                "role_id": assigned_role[1]
            }
        }

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        conn.close()


@router.delete('/admin/revoke_roles')
def revoke_roles(
    data: AssignRoleRequest,
    current_user: dict = Depends(require_role(['Admin']))
):

    conn = get_db_connection()

    try:
        with conn.cursor() as cursor:

            # STEP 1: Check whether the role assignment exists
            cursor.execute(
                """
                SELECT 1 FROM user_roles
                WHERE user_id = %s AND role_id = %s
                """,
                (data.user_id, data.role_id)
            )

            assignment = cursor.fetchone()

            if assignment is None:
                raise HTTPException(
                    status_code=404,
                    detail="Role assignment not found"
                )

            # STEP 2: Get the role name
            cursor.execute(
                """
                SELECT role_name
                FROM roles
                WHERE role_id = %s
                """,
                (data.role_id,)
            )

            role = cursor.fetchone()

            # STEP 3: Prevent removal of the last Admin
            if role[0] == "Admin":

                cursor.execute(
                    """
                    SELECT COUNT(*)
                    FROM user_roles AS ur
                    JOIN roles AS r
                        ON ur.role_id = r.role_id
                    WHERE r.role_name = 'Admin'
                    """
                )

                admin_count = cursor.fetchone()[0]

                if admin_count <= 1:
                    raise HTTPException(
                        status_code=400,
                        detail="Cannot remove the last Admin"
                    )

            # STEP 4: Delete the role assignment
            query = """
                DELETE FROM user_roles
                WHERE user_id = %s AND role_id = %s
                RETURNING user_id, role_id;
            """

            cursor.execute(query, (data.user_id, data.role_id))

            result = cursor.fetchone()

            conn.commit()

            return {
                "message": "Role revoked successfully",
                "revoked_role": {
                    "user_id": result[0],
                    "role_id": result[1]
                }
            }

    except HTTPException:
        conn.rollback()
        raise

    except Exception as e:
        conn.rollback()
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        conn.close()



# ------------------------------------

# RBAC ON DOCUMENT

# -----------------------------

def check_document_permission(user_id: int, document_id: int):

    conn = get_db_connection()

    try:
        with conn.cursor() as cursor:

            query = """
                SELECT 1
                FROM user_roles AS us

                JOIN document_permissions AS dp
                    ON us.role_id = dp.role_id

                JOIN documents AS d
                    ON d.document_id = dp.document_id

                WHERE us.user_id = %s
                AND dp.document_id = %s
                AND d.is_active = TRUE

                LIMIT 1;
            """

            cursor.execute(query, (user_id, document_id))

            result = cursor.fetchone()

            if result is None:
                return False

            return True

    finally:
        conn.close()

@router.get("documents-retrieve")

def get_documents(
    document_id:int,
    current_user = Depends(get_current_user)
):

    conn = get_db_connection()

    try:
         with conn.cursor() as cursor:

            query = """
            SELECT * FROM documents WHERE document_id = %s AND is_active=TRUE

            """

            cursor.execute(query,(document_id,))

            result = cursor.fetchone()

            if result is None:
                raise HTTPException(
                    status_code=404,
                    detail="Document Doesnt Exist"
                ) 

            user_id = current_user['user_id']
            has_permission = check_document_permission(
                user_id=user_id,
                document_id=document_id
            )

            if not has_permission:
                raise HTTPException(
                    status_code=403,
                    detail="U doent have role to access this documents"
                )


            return{
                'message':'Document Access Granted',
                'documents':{
                    'document_id':result[0],
                    'title':result[1],
                    'file_name':result[4],
                    'is_active':result[-3]
                }
            }


    finally:
        conn.close()



# ---------------------------

#  Allowed Document 

# ----------------

def get_allowed_document(user_id: int):

    conn = get_db_connection()

    try:
        with conn.cursor() as cursor:

            query = """
                SELECT DISTINCT ON (d.document_id)
                    d.document_id,
                    dp.permission_id,
                    d.title
                FROM documents AS d
                JOIN document_permissions AS dp
                    ON dp.document_id = d.document_id
                JOIN user_roles AS ur
                    ON ur.role_id = dp.role_id
                WHERE ur.user_id = %s
                AND d.is_active = TRUE
                ORDER BY d.document_id;
            """

            cursor.execute(query, (user_id,))

            result = cursor.fetchall()

            documents = []

            for row in result:
                documents.append({
                    "document_id": row[0],
                    "permission_id": row[1],
                    "title": row[2]
                })

            return {
                "message": "Allowed Documents",
                "total_documents": len(documents),
                "documents": documents
            }

    finally:
        conn.close()


if __name__=="__main__":
    print(get_user_role(user_id = 1))
    print(get_user_role(user_id=2))
    print(check_document_permission(1, 6))

    print(get_allowed_document(2))



