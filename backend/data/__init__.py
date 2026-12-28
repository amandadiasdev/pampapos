"""Data: thin data layer, the only place that talks to Firebase.

Exposes a persistence interface the domain depends on, keeping the Firebase
SDK isolated here so the domain stays testable and the I/O stays in one place.
"""
