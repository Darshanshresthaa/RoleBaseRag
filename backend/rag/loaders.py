from backend.database import get_db_connection
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader,UnstructuredExcelLoader


def load_document(file_name:str)->list:


    if not isinstance(file_name,str):
        file_name = str(file_name)

    path =Path(file_name)

    if path.suffix.lower() == '.pdf':
        loader = PyPDFLoader(file_name)

    elif path.suffix.lower() == '.xlsx':
        loader = UnstructuredExcelLoader(
            file_name,
            mode='elements'
        )

    else:
        raise ValueError("Provided Document Format Doesnt Support")


    documents = loader.load()
    return documents





def get_document_metadata():

    conn = get_db_connection()


    meta_data = {}

    with conn.cursor() as cursor:

        query = """ 
            SELECT DISTINCT document_id,title,file_name,is_active FROM documents WHERE is_active = TRUE  ORDER BY document_id DESC;
        """

        cursor.execute(query)

        result = cursor.fetchall()

        for row in result:
            meta_data[row[2]] = {
                'document_id':row[0],
                'title':row[1],
                'is_active':row[3]
            }


        return meta_data


def load_all_documents(file_dir)->list:

    documents = []

    meta_data = get_document_metadata()

    if not isinstance(file_dir,Path):
        file_dir = Path(file_dir)

    for file in file_dir.rglob("*"):

        if file.is_file():

            if file.suffix.lower() in ['.pdf','.xlsx']:

                document = load_document(str(file))

                file_name = file.name

                if file_name not in meta_data:
                    print(f"Given File Name :  {file_name} Not found in Postgres DB")
                    continue


                db_metedata = meta_data[file_name]

                for doc in document:
                    doc.metadata['document_id'] = db_metedata['document_id']
                    doc.metadata['title'] = db_metedata['title']
                    doc.metadata['is_active'] = db_metedata['is_active']


                documents.extend(document)


    return documents


