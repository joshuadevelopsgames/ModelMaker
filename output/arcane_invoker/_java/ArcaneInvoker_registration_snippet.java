// ── Add to your ModEntities.java registry ──────────────────────

public static final DeferredHolder<EntityType<?>, EntityType<ArcaneInvokerEntity>> ARCANE_INVOKER =
    ENTITY_TYPES.register("arcane_invoker",
        () -> EntityType.Builder.of(ArcaneInvokerEntity::new, MobCategory.MONSTER)
            .sized(0.6f, 1.95f)
            .build("arcane_invoker"));

// ── Add to your mod event handler for attribute registration ───

@SubscribeEvent
public static void registerAttributes(EntityAttributeCreationEvent event) {
    event.put(ARCANE_INVOKER.get(), ArcaneInvokerEntity.createAttributes().build());
}

// ── Add to your client event handler for renderer registration ─

@SubscribeEvent
public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
    event.registerEntityRenderer(ARCANE_INVOKER.get(), ArcaneInvokerRenderer::new);
}
