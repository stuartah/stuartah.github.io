"""Current exact checks; obsolete planted-context checks are historical."""
import json
from finite_checks import hash_cases, restriction_fibers, odd_split_telescoping
print(json.dumps({"hash_cases": hash_cases(), "affine_restriction": restriction_fibers(), "odd_split": odd_split_telescoping()}, indent=2))
