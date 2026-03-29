// ── Add to your ModEntities.java registry ──────────────────────

public static final DeferredHolder<EntityType<?>, EntityType<EvilEvokerEntity>> EVIL_EVOKER =
    ENTITY_TYPES.register("evil_evoker",
        () -> EntityType.Builder.of(EvilEvokerEntity::new, MobCategory.MONSTER)
            .sized(0.6f, 1.95f)
            .build("evil_evoker"));

// ── Add to your mod event handler for attribute registration ───

@SubscribeEvent
public static void registerAttributes(EntityAttributeCreationEvent event) {
    event.put(EVIL_EVOKER.get(), EvilEvokerEntity.createAttributes().build());
}

// ── Add to your client event handler for renderer registration ─

@SubscribeEvent
public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
    event.registerEntityRenderer(EVIL_EVOKER.get(), EvilEvokerRenderer::new);
}
