// ── Add to your ModEntities.java registry ──────────────────────

public static final DeferredHolder<EntityType<?>, EntityType<ViewerZombieEntity>> VIEWER_ZOMBIE =
    ENTITY_TYPES.register("viewer_zombie",
        () -> EntityType.Builder.of(ViewerZombieEntity::new, MobCategory.MONSTER)
            .sized(0.6f, 1.95f)
            .build("viewer_zombie"));

// ── Add to your mod event handler for attribute registration ───

@SubscribeEvent
public static void registerAttributes(EntityAttributeCreationEvent event) {
    event.put(VIEWER_ZOMBIE.get(), ViewerZombieEntity.createAttributes().build());
}

// ── Add to your client event handler for renderer registration ─

@SubscribeEvent
public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
    event.registerEntityRenderer(VIEWER_ZOMBIE.get(), ViewerZombieRenderer::new);
}
