// ── Add to your ModEntities.java registry ──────────────────────

public static final DeferredHolder<EntityType<?>, EntityType<ArcaneMageEntity>> ARCANE_MAGE =
    ENTITY_TYPES.register("arcane_mage",
        () -> EntityType.Builder.of(ArcaneMageEntity::new, MobCategory.MONSTER)
            .sized(0.6f, 1.95f)
            .build("arcane_mage"));

// ── Add to your mod event handler for attribute registration ───

@SubscribeEvent
public static void registerAttributes(EntityAttributeCreationEvent event) {
    event.put(ARCANE_MAGE.get(), ArcaneMageEntity.createAttributes().build());
}

// ── Add to your client event handler for renderer registration ─

@SubscribeEvent
public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
    event.registerEntityRenderer(ARCANE_MAGE.get(), ArcaneMageRenderer::new);
}
