"""Firestore data-layer implementation for Production and Venue entities.

Provides the concrete ProductionStore class which handles persistence
and retrieval of student productions and publication venues using Google Cloud Firestore.
"""

from domain.production import Production, Venue, CreditableActivity
from data.firebase import get_db


class ProductionStore:
    """Concrete data-layer interface for production and venue operations.

    This class communicates directly with Firebase/Firestore, encapsulating
    the database logic so the domain layer remains purely focused on business rules.
    """

    def save_production(self, production: CreditableActivity) -> str:
        """Persists a new CreditableActivity or Production entity to the database.

        Args:
            production (CreditableActivity): The domain entity to be saved.

        Returns:
            str: The newly generated Firestore document ID.
        """
        db = get_db()
        doc_ref = db.collection("productions").document()
        data = {
            "student_id": production.student_id,
            "title": production.title,
            "year": production.year,
            "proof_path": production.proof_path,
            "observation": production.observation,
            "status": production.status,
            "type": getattr(production, "type", "publication"),
        }
        if isinstance(production, Production):
            data["venue_id"] = production.venue_id
            data["assessments"] = production.assessments
        else:
            data["venue_id"] = ""
            data["assessments"] = {}
        doc_ref.set(data)
        return doc_ref.id

    def save_venue(self, venue: Venue) -> str:
        """Persists a new Venue and returns its generated document ID.

        Args:
            venue (Venue): The venue domain entity to save.

        Returns:
            str: The newly generated Firestore document ID for the venue.
        """
        db = get_db()
        doc_ref = db.collection("venues").document()
        doc_ref.set(
            {
                "name": venue.name,
                "kind": venue.kind,
                "issn": venue.issn,
                "observation": venue.observation,
                "assessments": venue.assessments,
            }
        )
        return doc_ref.id

    def get_proof_path(self, production_id: str) -> str:
        """Returns the disk path of a production's proof file.

        Args:
            production_id (str): Document ID of the production.

        Returns:
            proof_path (str): Stored path of the proof file.

        Raises:
            ValueError: If no production document is found with the given id.
        """
        db = get_db()
        doc = db.collection("productions").document(production_id).get()
        if not doc.exists:
            raise ValueError(f"Produção '{production_id}' não encontrada.")
        return (doc.to_dict() or {}).get("proof_path", "")

    def get_venue(self, venue_id: str) -> Venue:
        """Retrieves a Venue entity by its unique identifier.

        Args:
            venue_id (str): The document ID of the venue to fetch.

        Returns:
            Venue: The populated Venue domain entity.

        Raises:
            ValueError: If no venue document is found with the given venue_id.
        """
        db = get_db()
        doc = db.collection("venues").document(venue_id).get()
        if not doc.exists:
            raise ValueError(f"Veículo '{venue_id}' não encontrado.")

        data = doc.to_dict() or {}
        return Venue(
            venue_id=venue_id,
            name=data.get("name", ""),
            kind=data.get("kind", ""),
            issn=data.get("issn", ""),
            observation=data.get("observation", ""),
            assessments=data.get("assessments", {}),
        )

    def get_venue_by_issn(self, issn: str) -> Venue | None:
        """Returns the registered Venue carrying a given ISSN, or None if unmatched.

        Args:
            issn (str): ISSN coming from a DOI lookup.

        Returns:
            venue (Venue | None): The matching Venue, or None when none is registered.
        """
        db = get_db()
        docs = db.collection("venues").where("issn", "==", issn).limit(1).stream()
        for doc in docs:
            data = doc.to_dict() or {}
            return Venue(
                venue_id=doc.id,
                name=data.get("name", ""),
                kind=data.get("kind", ""),
                issn=data.get("issn", ""),
                observation=data.get("observation", ""),
                assessments=data.get("assessments", {}),
            )
        return None

    def list_productions_by_student(self, student_id: str) -> list[dict]:
        """Retrieves all registered productions for a specific student.

        Args:
            student_id (str): The enrollment identifier of the student.

        Returns:
            list[dict]: Production documents, each including its document id.
        """
        db = get_db()
        docs = db.collection("productions").where("student_id", "==", student_id).stream()

        results = []
        for doc in docs:
            data = doc.to_dict() or {}
            results.append(
                {
                    "id": doc.id,
                    "student_id": data.get("student_id", ""),
                    "title": data.get("title", ""),
                    "year": data.get("year", 0),
                    "venue_id": data.get("venue_id", ""),
                    "proof_path": data.get("proof_path", ""),
                    "observation": data.get("observation", ""),
                    "assessments": data.get("assessments", {}),
                    "status": data.get("status", "pending"),
                    "justification": data.get("justification", ""),
                    "type": data.get("type", "publication"),
                }
            )
        return results

    def list_venues(self) -> list[Venue]:
        """Retrieves all available publication venues from the database.

        Returns:
            list[Venue]: A list of all Venue domain entities currently registered.
        """
        db = get_db()
        docs = db.collection("venues").stream()

        results = []
        for doc in docs:
            data = doc.to_dict() or {}
            results.append(
                Venue(
                    venue_id=doc.id,
                    name=data.get("name", ""),
                    kind=data.get("kind", ""),
                    issn=data.get("issn", ""),
                    observation=data.get("observation", ""),
                    assessments=data.get("assessments", {}),
                )
            )
        return results

    def list_relevance_metrics(self) -> list[dict]:
        """Retrieves the registered relevance metrics (Qualis, FWCI, ...).

        Returns:
            metrics (list[dict]): Each with metric_id, name, anchor, value_kind.
        """
        db = get_db()
        docs = db.collection("relevance_metrics").stream()

        results = []
        for doc in docs:
            data = doc.to_dict() or {}
            results.append(
                {
                    "metric_id": doc.id,
                    "name": data.get("name", ""),
                    "anchor": data.get("anchor", ""),
                    "value_kind": data.get("value_kind", ""),
                }
            )
        return results

    def update_venue(self, venue: Venue) -> None:
        """Updates mutable Venue fields in Firestore.

        Args:
            venue (Venue): Venue data with existing venue_id.

        Raises:
            ValueError: If no venue document is found with the given venue_id.
        """
        db = get_db()
        doc_ref = db.collection("venues").document(venue.venue_id)
        doc_snapshot = doc_ref.get()

        if not doc_snapshot.exists:
            raise ValueError(f"Veículo '{venue.venue_id}' não encontrado para atualização.")

        doc_ref.update(
            {
                "name": venue.name,
                "kind": venue.kind,
                "issn": venue.issn,
                "observation": venue.observation,
                "assessments": venue.assessments,
            }
        )
