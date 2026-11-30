# 0002. Enforce pickup authorization in a service layer, not the router or the DB

## Status
Accepted

## Context
`POST /pickup-events` must reject a request where the guardian is not authorized to pick up the given student — i.e. the `StudentGuardianAssociation` row for that `(student_id, guardian_id)` pair either doesn't exist or has `can_pickup=False`. This check needs a place to live: the router (where the request is first handled), the database (as a constraint or trigger), or a separate layer between the two.

## Decision
Put the check in a service function (`create_pickup_event_service` in `services/pickup_event.py`) that the router calls instead of talking to the session directly. The router's only job is translating the service's outcome into HTTP: catching a `ValueError` from the service and turning it into a `403 Forbidden`. The service owns the actual rule — querying the association, checking `can_pickup`, and only then constructing and committing the `PickupEvent`.

## Alternatives considered
- **In the router.** Works for one rule, but routers are meant to handle HTTP concerns (parsing, status codes, auth headers), not domain rules. As soon as a second caller needs to create a pickup event the same way — a background job, an admin override endpoint, a future bulk-import script — the rule would need to be copy-pasted or the router logic imported from an odd place.
- **In the database**, as a `CHECK` constraint or trigger. Rejected: the rule depends on a *different row* (`StudentGuardianAssociation.can_pickup`) than the one being inserted (`PickupEvent`), which Postgres `CHECK` constraints can't reference. A trigger could do it, but then the business rule is written in PL/pgSQL instead of Python, is invisible to anyone reading the application code, and is much harder to unit test without a real database.

## Consequences
- Gain: the router stays thin and swappable — it only knows "call the service, map `ValueError` to 403." The rule itself is unit-testable by calling the service directly, without going through HTTP at all, if that's ever useful.
- Gain: any future caller that needs to create a pickup event (not just this one router) reuses the same guarantee automatically, since there's exactly one path into the database for this write.
- Cost: an extra layer and an extra file for what is currently a single `if` check — pure overhead today, justified by where Stage 1 said this pattern needs to go (every stage from here adds more cross-cutting rules: tenant isolation in Stage 4, feature flags in Stage 5), not by the complexity of this one rule in isolation.
- Open question, flagged but not yet resolved: the service currently takes `session: AsyncSession = Depends(get_session)` as a parameter default, which only means something inside FastAPI's own dependency injection. Called directly (e.g. from a test or a script), that default is misleading — it looks like it provides a session but doesn't actually invoke `Depends`. Worth revisiting once a second caller exists.
