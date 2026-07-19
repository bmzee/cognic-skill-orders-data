# cognic-skill-orders-data

Instruction-only governed AgentOS skill for order, customer, store, product,
revenue, quantity, and product-review analysis over the Oracle CO sample
schema. It carries guidance and a golden corpus; it has no executable entry
point and no runtime dependencies.

| contract | value |
|---|---|
| skill id | `orders-data` |
| mode | `instruction` |
| scope taught | `orders` |
| governed tool | `cognic-tool-oracle-schema/run_readonly_query` |
| views | `CO.V_ORDERS_FLAT`, `CO.V_ORDER_ITEMS`, `CO.V_PRODUCT_REVIEWS_FLAT` |
| risk tier | `read_only` |
| corpus | 23 ratified cases in `golden/queries.jsonl` |

The kernel hosts `SKILL.md` read-only. Authority remains in the asking user's
assignment, data-scope entitlement, signed query context, and Oracle view-only
proxy identity. `referenced_tools` is reviewer evidence, not an authorization
grant.

The skill teaches two JSON layers: use the pre-flattened review view first;
project only required scalar fields from `PRODUCT_DETAILS` when the flattened
views do not carry them. Raw JSON documents are never a result surface.

## Development

```sh
uv lock --check
uv sync --frozen --extra dev
uv run --extra dev pytest -q
uv run --extra dev ruff check src tests
uv run --extra dev ruff format --check src tests
uv run --extra dev mypy src tests
```

`agentos validate .` additionally requires the declared attestation files.
CI creates non-publishable placeholders only for that shape check. The real
wheel and attestation bundle are produced by the protected release lane under
operator signing-key custody; release assets are never committed.
