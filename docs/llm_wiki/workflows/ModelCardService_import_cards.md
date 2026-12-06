# ModelCardService_import_cards

**Entry point:** `model_card_service.ModelCardService.import_cards`
**Modules involved:** [authority](../modules/authority.md), [commands](../modules/commands.md), [model_card_service](../modules/model_card_service.md), [models_model_card](../modules/models_model_card.md), [schemas_model_card](../modules/schemas_model_card.md)

> Create new cards and replace existing ones from a batch.

Each card is checked on its own: one that is refused does not stop the
others. A dry run reports the same outcome and writes nothing. A card
whose content already matches is reported as unchanged and keeps its
revision, so repeating a batch is safe.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `schemas_model_card.ModelCardImportReport`
2. `authority.internal_authority`
3. `schemas_model_card.ModelCardImportRefusal`
4. `models_model_card.ModelCard`
5. `commands.commit_or_flush`
6. `commands.commit_or_flush`

## Touches

- [authority](../modules/authority.md)
- [commands](../modules/commands.md)
- [model_card_service](../modules/model_card_service.md)
- [models_model_card](../modules/models_model_card.md)
- [schemas_model_card](../modules/schemas_model_card.md)

## Behavior

This workflow starts at `model_card_service.ModelCardService.import_cards`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
