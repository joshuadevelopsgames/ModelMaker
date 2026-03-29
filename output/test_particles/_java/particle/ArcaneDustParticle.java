package kingdom.smp.particle;

import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.*;
import net.minecraft.core.particles.SimpleParticleType;

public class ArcaneDustParticle extends TextureSheetParticle {
    private final SpriteSet spriteSet;
    private final float baseScale;
    private final float startR, startG, startB;

    protected ArcaneDustParticle(ClientLevel level, double x, double y, double z,
                               double xSpeed, double ySpeed, double zSpeed,
                               SpriteSet spriteSet, float r, float g, float b) {
        super(level, x, y, z, xSpeed, ySpeed, zSpeed);
        this.spriteSet = spriteSet;
        this.xd = xSpeed;
        this.yd = ySpeed;
        this.zd = zSpeed;
        this.gravity = 0.0f;
        this.friction = 0.96f;
        this.lifetime = 10 + this.random.nextInt(21);
        this.baseScale = 0.3f + this.random.nextFloat() * 0.1f;
        this.quadSize = this.baseScale;
        this.hasPhysics = false;
        this.startR = r;
        this.startG = g;
        this.startB = b;
        this.setColor(r, g, b);
        this.setSpriteFromAge(spriteSet);
    }

    @Override
    public ParticleRenderType getRenderType() {
        return ParticleRenderType.PARTICLE_SHEET_LIT;
    }

    @Override
    public void tick() {
        this.xo = this.x;
        this.yo = this.y;
        this.zo = this.z;

        if (this.age++ >= this.lifetime) {
            this.remove();
            return;
        }

        // Fade out near end of life
        float lifeProgress = (float) this.age / (float) this.lifetime;
        if (lifeProgress > 0.7f) {
            float fadeProgress = (lifeProgress - 0.7f) / 0.3f;
            this.alpha = 1.0f - fadeProgress;
        }

        // Scale down near end of life
        float lifeProgress = (float) this.age / (float) this.lifetime;
        this.quadSize = this.baseScale * (1.0f - lifeProgress * 0.5f);

        this.setSpriteFromAge(this.spriteSet);
        this.move(this.xd, this.yd, this.zd);
        this.xd *= 0.96;
        this.yd *= 0.96;
        this.zd *= 0.96;
    }

    @Override
    public int getLightColor(float partialTick) {
        return 0xF000F0; // fullbright
    }

    public static class Provider implements ParticleProvider<SimpleParticleType> {
        private final SpriteSet spriteSet;

        public Provider(SpriteSet spriteSet) {
            this.spriteSet = spriteSet;
        }

        @Override
        public Particle createParticle(SimpleParticleType type, ClientLevel level,
                                       double x, double y, double z,
                                       double xSpeed, double ySpeed, double zSpeed) {
            return new ArcaneDustParticle(level, x, y, z, xSpeed, ySpeed, zSpeed, this.spriteSet);
        }
    }
}
