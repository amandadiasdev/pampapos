"""Firestore access for selective data transfer."""

from data.firebase import get_db


class DataTransferStore:
    """Reads and writes whitelisted Firestore collections for data transfer."""

    def list_records(self, collection_name: str) -> list[dict[str, object]]:
        """Returns documents with their Firestore identifiers.

        Args:
            collection_name (str): Whitelisted collection selected by the domain service.

        Returns:
            records (list[dict[str, object]]): Document identifiers and stored data.
        """
        documents = get_db().collection(collection_name).stream()
        return [
            {"document_id": document.id, "data": document.to_dict()}
            for document in documents
            if document.to_dict() is not None
        ]

    def get_record(self, collection_name: str, document_id: str) -> dict[str, object] | None:
        """Returns one document's stored fields.

        Args:
            collection_name (str): Whitelisted collection containing the document.
            document_id (str): Firestore document identifier.

        Returns:
            data (dict[str, object] | None): Stored fields, or None when absent.
        """
        document = get_db().collection(collection_name).document(document_id).get()
        return document.to_dict() if document.exists else None

    def merge_records(self, records: list[dict[str, object]]) -> None:
        """Atomically merges validated records into Firestore.

        Args:
            records (list[dict[str, object]]): Collection, document identifier, and data entries.
        """
        database = get_db()
        batch = database.batch()
        for record in records:
            document = database.collection(record["collection_name"]).document(record["document_id"])
            batch.set(document, record["data"], merge=True)
        batch.commit()
