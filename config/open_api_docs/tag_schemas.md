These schemas define the formal contract for API v1.

Each resource has a single, clearly scoped representation. Response shapes are consistent across endpoints, and related concerns (such as partial updates or enumerated values) are modeled explicitly rather than implicitly.

The schema design favors:

- Stable and predictable field structures  
- Explicit relationships between resources  
- Dedicated PATCH schemas for partial updates  
- Enumerated types for constrained values  
- Consistent error responses  

Because the OpenAPI document is generated directly from the implementation, the published schema always reflects actual runtime behavior.

These definitions represent the authoritative boundary of API v1 and are intended to remain structurally stable throughout the lifecycle of this version.