# Nexus Workspace Solutions - Document Package

Fictional co-working company documents for an RBAC Agentic RAG project. All data is fictional.

## Folder layout
- knowledge_base/public/        -> 01-05, all roles
- knowledge_base/receptionist/  -> 06-07, Admin + Receptionist
- knowledge_base/facilities/    -> 08-09, Admin + Facilities
- knowledge_base/finance/       -> 10-11, Admin + Finance
- knowledge_base/admin/         -> 12, Admin only
- reference/                    -> master company information sheet and consistency matrix (not part of the RAG knowledge base)
- documents_manifest.csv / .json -> filename, path, access level and authorized roles for each document (use for RBAC metadata)

## Role access
| Role | Folders it can read |
|---|---|
| Admin | all knowledge_base folders |
| Member | public |
| Receptionist | public, receptionist |
| Facilities | public, facilities |
| Finance | public, finance |
