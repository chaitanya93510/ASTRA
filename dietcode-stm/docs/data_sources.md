# DietCode STM Data Sources

DietCode STM Phase 6 introduces dynamic multi-source orbital data ingestion, with a particular focus on Space-Track as the primary external provider.

## Data Architecture

The ingestion pipeline is designed to decouple the scientific computation (SGP4, ML, Monte Carlo) from the raw external API structures.

```text
Space-Track / External API
            │
            ↓
    Provider Abstraction
            │
            ↓
  Normalization & Validation
            │
            ↓
    JSON Cache Layer
            │
            ↓
       Apache Spark
            │
            ↓
  Conjunction Analysis
```

## Supported Modes

DietCode can run in two modes, configured via `orbital_data_mode` in the environment settings:

### 1. DEMO Mode (`orbital_data_mode="demo"`)
Uses a local synthetic dataset (`data/demo_orbitals.json`). This mode requires no credentials, no internet connection, and allows rapid execution of the entire pipeline during prototype judging.

### 2. LIVE Mode (`orbital_data_mode="live"`)
Uses the Space-Track API. Requires valid Space-Track credentials in the environment (`SPACETRACK_USERNAME`, `SPACETRACK_PASSWORD`).

## Space-Track Integration

When in LIVE mode, the system authenticates via `/ajaxauth/login` and retrieves up to 1,000 active payloads from `/basicspacedata/query/class/gp/.../format/json`. 

This GP (General Perturbation) JSON data provides explicitly parsed TLE components (`TLE_LINE1`, `TLE_LINE2`, `NORAD_CAT_ID`), which are immediately validated through the `TLEModel` schema. Valid records are normalized and written to `data/live_orbitals.json`, which Spark then ingests.

### Security
Credentials must remain exclusively in backend environment variables. The frontend never receives, transmits, or logs Space-Track passwords. Authentication tokens are managed entirely by the backend `requests.Session` (or `httpx.Client`).

### Limitations & Attribution
- Space-Track data retrieval is rate-limited and subjected to external usage policies. Do not abuse the refresh endpoint.
- **IMPORTANT**: Space-Track GP data does NOT imply live telemetry. The orbital mechanics propagated by DietCode are analytical SGP4 estimations. This data must not be used to automatically maneuver live spacecraft.
