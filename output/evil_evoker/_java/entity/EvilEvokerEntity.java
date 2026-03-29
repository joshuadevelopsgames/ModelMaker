package kingdom.smp.entity;

import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.*;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import software.bernie.geckolib.animatable.GeoEntity;
import software.bernie.geckolib.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.animation.*;
import software.bernie.geckolib.util.GeckoLibUtil;

public class EvilEvokerEntity extends Monster implements GeoEntity {

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);

    /**
     * When true the evoker uses the crossed-arm (villager-style) pose.
     * When false, arms swing independently (combat / casting stance).
     * Defaults to true — arms crossed when idle, uncrossed during combat.
     */
    private boolean armsCrossed = true;

    public EvilEvokerEntity(EntityType<? extends Monster> type, Level level) {
        super(type, level);
    }

    // ── Attributes ──────────────────────────────────────────────
    public static AttributeSupplier.Builder createAttributes() {
        return Monster.createMonsterAttributes()
            .add(Attributes.MAX_HEALTH, 30.0)
            .add(Attributes.ATTACK_DAMAGE, 5.0)
            .add(Attributes.MOVEMENT_SPEED, 0.25)
            .add(Attributes.FOLLOW_RANGE, 35.0)
            .add(Attributes.ARMOR, 0.0)
            .add(Attributes.KNOCKBACK_RESISTANCE, 0.0);
    }

    // ── AI Goals ────────────────────────────────────────────────
    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.goalSelector.addGoal(2, new MeleeAttackGoal(this, 1.0D, false));
        this.goalSelector.addGoal(5, new MoveTowardsRestrictionGoal(this, 0.8D));
        this.goalSelector.addGoal(7, new WaterAvoidingRandomStrollGoal(this, 0.8D));
        this.goalSelector.addGoal(8, new LookAtPlayerGoal(this, Player.class, 8.0F));
        this.goalSelector.addGoal(8, new RandomLookAroundGoal(this));

        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, true));
    }

    // ── Pose helpers ────────────────────────────────────────────
    public boolean isArmsCrossed() {
        return armsCrossed;
    }

    public void setArmsCrossed(boolean crossed) {
        this.armsCrossed = crossed;
    }

    // ── Geckolib Animation ──────────────────────────────────────
    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
        controllers.add(new AnimationController<>(this, "main", 5, this::mainController));
    }

    private PlayState mainController(AnimationState<EvilEvokerEntity> state) {
        // Attack takes priority — always uses separate arms
        if (this.swinging) {
            this.armsCrossed = false;
            state.setAnimation(RawAnimation.begin()
                .thenPlay("animation.kingdom20.evil_evoker.uncross_arms")
                .thenPlay("animation.kingdom20.evil_evoker.attack"));
            return PlayState.CONTINUE;
        }

        if (armsCrossed) {
            // Crossed-arm mode (villager-style)
            if (state.isMoving()) {
                state.setAnimation(RawAnimation.begin()
                    .thenLoop("animation.kingdom20.evil_evoker.crossed_arms_walk"));
            } else {
                state.setAnimation(RawAnimation.begin()
                    .thenLoop("animation.kingdom20.evil_evoker.crossed_arms_idle"));
            }
        } else {
            // Separate-arm mode (combat/casting)
            if (state.isMoving()) {
                state.setAnimation(RawAnimation.begin()
                    .thenLoop("animation.kingdom20.evil_evoker.walk"));
            } else {
                state.setAnimation(RawAnimation.begin()
                    .thenLoop("animation.kingdom20.evil_evoker.idle"));
            }
        }
        return PlayState.CONTINUE;
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }
}
