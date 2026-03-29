"""
NeoForge Java Code Generator

Generates the three core Java classes needed for a Geckolib entity:
1. Entity class — extends Monster/PathfinderMob/etc with GeoEntity
2. Model class — extends GeoModel, points to .geo.json and texture
3. Renderer class — extends GeoEntityRenderer

Targets: NeoForge 1.21.x + Geckolib 4.x
"""

from ..knowledge.humanoid import EntityArchetype


def _to_pascal_case(snake: str) -> str:
    """Convert snake_case to PascalCase."""
    return "".join(word.capitalize() for word in snake.split("_"))


def _to_title(snake: str) -> str:
    """Convert snake_case to Title Words."""
    return " ".join(word.capitalize() for word in snake.split("_"))


def generate_entity_class(
    mod_id: str,
    entity_name: str,
    package: str,
    base_class: str = "Monster",
    health: float = 20.0,
    attack_damage: float = 3.0,
    movement_speed: float = 0.25,
    follow_range: float = 35.0,
    armor: float = 0.0,
    knockback_resistance: float = 0.0,
) -> str:
    """Generate the entity Java class."""
    pascal = _to_pascal_case(entity_name)

    return f'''package {package}.entity;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.*;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.{base_class};
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.animation.*;
import software.bernie.geckolib.util.GeckoLibUtil;

public class {pascal}Entity extends {base_class} implements GeoEntity {{

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);

    public {pascal}Entity(EntityType<? extends {base_class}> type, Level level) {{
        super(type, level);
    }}

    // ── Attributes ──────────────────────────────────────────────
    public static AttributeSupplier.Builder createAttributes() {{
        return {base_class}.createMonsterAttributes()
            .add(Attributes.MAX_HEALTH, {health})
            .add(Attributes.ATTACK_DAMAGE, {attack_damage})
            .add(Attributes.MOVEMENT_SPEED, {movement_speed})
            .add(Attributes.FOLLOW_RANGE, {follow_range})
            .add(Attributes.ARMOR, {armor})
            .add(Attributes.KNOCKBACK_RESISTANCE, {knockback_resistance});
    }}

    // ── AI Goals ────────────────────────────────────────────────
    @Override
    protected void registerGoals() {{
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new MeleeAttackGoal(this, 1.0D, false));
        this.goalSelector.addGoal(5, new MoveTowardsRestrictionGoal(this, 0.8D));
        this.goalSelector.addGoal(7, new WaterAvoidingRandomStrollGoal(this, 0.8D));
        this.goalSelector.addGoal(8, new LookAtPlayerGoal(this, Player.class, 8.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));

        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }}

    // ── Geckolib Animation ──────────────────────────────────────
    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {{
        controllers.add(new AnimationController<>(this, "main", 5, this::mainController));
    }}

    private PlayState mainController(AnimationState<{pascal}Entity> state) {{
        if (state.isMoving()) {{
            state.setAnimation(RawAnimation.begin().thenLoop("animation.{mod_id}.{entity_name}.walk"));
            return PlayState.CONTINUE;
        }}
        if (this.swinging) {{
            state.setAnimation(RawAnimation.begin().thenPlay("animation.{mod_id}.{entity_name}.attack"));
            return PlayState.CONTINUE;
        }}
        state.setAnimation(RawAnimation.begin().thenLoop("animation.{mod_id}.{entity_name}.idle"));
        return PlayState.CONTINUE;
    }}

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {{
        return cache;
    }}
}}
'''


def generate_model_class(
    mod_id: str,
    entity_name: str,
    package: str,
) -> str:
    """Generate the Geckolib GeoModel class."""
    pascal = _to_pascal_case(entity_name)

    return f'''package {package}.entity.client;

import net.minecraft.resources.ResourceLocation;
import {package}.entity.{pascal}Entity;
import software.bernie.geckolib.model.GeoModel;

public class {pascal}Model extends GeoModel<{pascal}Entity> {{

    private static final ResourceLocation MODEL =
        ResourceLocation.fromNamespaceAndPath("{mod_id}", "geo/{entity_name}.geo.json");
    private static final ResourceLocation TEXTURE =
        ResourceLocation.fromNamespaceAndPath("{mod_id}", "textures/entity/{entity_name}.png");
    private static final ResourceLocation ANIMATION =
        ResourceLocation.fromNamespaceAndPath("{mod_id}", "animations/{entity_name}.animation.json");

    @Override
    public ResourceLocation getModelResource({pascal}Entity entity) {{
        return MODEL;
    }}

    @Override
    public ResourceLocation getTextureResource({pascal}Entity entity) {{
        return TEXTURE;
    }}

    @Override
    public ResourceLocation getAnimationResource({pascal}Entity entity) {{
        return ANIMATION;
    }}
}}
'''


def generate_renderer_class(
    mod_id: str,
    entity_name: str,
    package: str,
    shadow_radius: float = 0.5,
) -> str:
    """Generate the Geckolib GeoEntityRenderer class."""
    pascal = _to_pascal_case(entity_name)

    return f'''package {package}.entity.client;

import net.minecraft.client.renderer.entity.EntityRendererProvider;
import {package}.entity.{pascal}Entity;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class {pascal}Renderer extends GeoEntityRenderer<{pascal}Entity> {{

    public {pascal}Renderer(EntityRendererProvider.Context context) {{
        super(context, new {pascal}Model());
        this.shadowRadius = {shadow_radius}f;
    }}
}}
'''


def generate_entity_registration(
    mod_id: str,
    entity_name: str,
    package: str,
    entity_width: float = 0.6,
    entity_height: float = 1.95,
) -> str:
    """Generate the entity type registration snippet."""
    pascal = _to_pascal_case(entity_name)
    upper = entity_name.upper()

    return f'''// ── Add to your ModEntities.java registry ──────────────────────

public static final DeferredHolder<EntityType<?>, EntityType<{pascal}Entity>> {upper} =
    ENTITY_TYPES.register("{entity_name}",
        () -> EntityType.Builder.of({pascal}Entity::new, MobCategory.MONSTER)
            .sized({entity_width}f, {entity_height}f)
            .build("{entity_name}"));

// ── Add to your mod event handler for attribute registration ───

@SubscribeEvent
public static void registerAttributes(EntityAttributeCreationEvent event) {{
    event.put({upper}.get(), {pascal}Entity.createAttributes().build());
}}

// ── Add to your client event handler for renderer registration ─

@SubscribeEvent
public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {{
    event.registerEntityRenderer({upper}.get(), {pascal}Renderer::new);
}}
'''
