// ── Add to your ModEntities.java registry ──────────────────────

public static final DeferredHolder<EntityType<?>, EntityType<DarkKnightEntity>> DARK_KNIGHT =
    ENTITY_TYPES.register("dark_knight",
        () -> EntityType.Builder.of(DarkKnightEntity::new, MobCategory.MONSTER)
            .sized(0.6f, 1.95f)
            .build("dark_knight"));

// ── Add to your mod event handler for attribute registration ───

@SubscribeEvent
public static void registerAttributes(EntityAttributeCreationEvent event) {
    event.put(DARK_KNIGHT.get(), DarkKnightEntity.createAttributes().build());
}

// ── Add to your client event handler for renderer registration ─

@SubscribeEvent
public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
    event.registerEntityRenderer(DARK_KNIGHT.get(), DarkKnightRenderer::new);
}
