"""
Java code generators for NeoForge custom particle types.

Generates:
  - SimpleParticleType registration (ModParticles.java)
  - Custom Particle class (extends TextureSheetParticle)
  - ParticleProvider (client-side factory)
  - Client event handler for provider registration
  - Particle JSON definition (sprite list)
"""

from typing import Optional, List


def _pascal(snake: str) -> str:
    """Convert snake_case to PascalCase."""
    return "".join(w.capitalize() for w in snake.split("_"))


def _package_path(package: str) -> str:
    """Convert Java package to directory path."""
    return package.replace(".", "/")


def generate_particle_class(
    mod_id: str,
    particle_name: str,
    package: str,
    base_class: str = "TextureSheetParticle",
    render_type: str = "PARTICLE_SHEET_TRANSLUCENT",
    has_custom_color: bool = True,
    has_gravity: bool = False,
    gravity_value: float = 0.0,
    friction_value: float = 0.96,
    has_fade: bool = True,
    emits_light: bool = False,
    lifetime_min: int = 10,
    lifetime_max: int = 30,
    initial_scale: float = 0.3,
    scale_over_lifetime: bool = True,
    alpha_fade: bool = True,
) -> str:
    """Generate a custom Particle class extending TextureSheetParticle."""
    pascal = _pascal(particle_name)

    gravity_line = f"        this.gravity = {gravity_value}f;" if has_gravity else "        this.gravity = 0.0f;"
    friction_line = f"        this.friction = {friction_value}f;"

    light_override = ""
    if emits_light:
        light_override = """
    @Override
    public int getLightColor(float partialTick) {
        return 0xF000F0; // fullbright
    }
"""

    fade_fields = ""
    fade_logic = ""
    if has_fade and alpha_fade:
        fade_logic = """
        // Fade out near end of life
        float lifeProgress = (float) this.age / (float) this.lifetime;
        if (lifeProgress > 0.7f) {
            float fadeProgress = (lifeProgress - 0.7f) / 0.3f;
            this.alpha = 1.0f - fadeProgress;
        }
"""

    scale_logic = ""
    if scale_over_lifetime:
        scale_logic = """
        // Scale down near end of life
        float lifeProgress = (float) this.age / (float) this.lifetime;
        this.quadSize = this.baseScale * (1.0f - lifeProgress * 0.5f);
"""

    color_fields = ""
    color_constructor = ""
    if has_custom_color:
        color_fields = """
    private final float startR, startG, startB;"""
        color_constructor = """
        this.startR = r;
        this.startG = g;
        this.startB = b;
        this.setColor(r, g, b);"""

    color_params = ", float r, float g, float b" if has_custom_color else ""
    color_args = ", r, g, b" if has_custom_color else ""

    return f"""package {package}.particle;

import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.*;
import net.minecraft.core.particles.SimpleParticleType;

public class {pascal}Particle extends TextureSheetParticle {{
    private final SpriteSet spriteSet;
    private final float baseScale;{color_fields}

    protected {pascal}Particle(ClientLevel level, double x, double y, double z,
                               double xSpeed, double ySpeed, double zSpeed,
                               SpriteSet spriteSet{color_params}) {{
        super(level, x, y, z, xSpeed, ySpeed, zSpeed);
        this.spriteSet = spriteSet;
        this.xd = xSpeed;
        this.yd = ySpeed;
        this.zd = zSpeed;
{gravity_line}
{friction_line}
        this.lifetime = {lifetime_min} + this.random.nextInt({lifetime_max - lifetime_min + 1});
        this.baseScale = {initial_scale}f + this.random.nextFloat() * 0.1f;
        this.quadSize = this.baseScale;
        this.hasPhysics = {str(has_gravity).lower()};{color_constructor}
        this.setSpriteFromAge(spriteSet);
    }}

    @Override
    public ParticleRenderType getRenderType() {{
        return ParticleRenderType.{render_type};
    }}

    @Override
    public void tick() {{
        this.xo = this.x;
        this.yo = this.y;
        this.zo = this.z;

        if (this.age++ >= this.lifetime) {{
            this.remove();
            return;
        }}
{fade_logic}{scale_logic}
        this.setSpriteFromAge(this.spriteSet);
        this.move(this.xd, this.yd, this.zd);
        this.xd *= {friction_value};
        this.yd *= {friction_value};
        this.zd *= {friction_value};
    }}
{light_override}
    public static class Provider implements ParticleProvider<SimpleParticleType> {{
        private final SpriteSet spriteSet;

        public Provider(SpriteSet spriteSet) {{
            this.spriteSet = spriteSet;
        }}

        @Override
        public Particle createParticle(SimpleParticleType type, ClientLevel level,
                                       double x, double y, double z,
                                       double xSpeed, double ySpeed, double zSpeed) {{
            return new {pascal}Particle(level, x, y, z, xSpeed, ySpeed, zSpeed, this.spriteSet);
        }}
    }}
}}
"""


def generate_color_particle_class(
    mod_id: str,
    particle_name: str,
    package: str,
    render_type: str = "PARTICLE_SHEET_TRANSLUCENT",
    gravity_value: float = 0.0,
    friction_value: float = 0.96,
    emits_light: bool = False,
    lifetime_min: int = 10,
    lifetime_max: int = 30,
    initial_scale: float = 0.3,
) -> str:
    """Generate a particle with custom ParticleOptions that carries RGB color data.

    This creates both the ParticleOptions and the Particle class with codec support.
    """
    pascal = _pascal(particle_name)

    light_override = ""
    if emits_light:
        light_override = """
    @Override
    public int getLightColor(float partialTick) {
        return 0xF000F0;
    }
"""

    return f"""package {package}.particle;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import io.netty.buffer.ByteBuf;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.*;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleType;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;

public class {pascal}Particle extends TextureSheetParticle {{
    private final SpriteSet spriteSet;
    private final float baseScale;

    protected {pascal}Particle(ClientLevel level, double x, double y, double z,
                               double xSpeed, double ySpeed, double zSpeed,
                               SpriteSet spriteSet, float r, float g, float b, float scale) {{
        super(level, x, y, z, xSpeed, ySpeed, zSpeed);
        this.spriteSet = spriteSet;
        this.xd = xSpeed;
        this.yd = ySpeed;
        this.zd = zSpeed;
        this.gravity = {gravity_value}f;
        this.friction = {friction_value}f;
        this.lifetime = {lifetime_min} + this.random.nextInt({lifetime_max - lifetime_min + 1});
        this.baseScale = scale;
        this.quadSize = scale;
        this.setColor(r, g, b);
        this.setSpriteFromAge(spriteSet);
    }}

    @Override
    public ParticleRenderType getRenderType() {{
        return ParticleRenderType.{render_type};
    }}

    @Override
    public void tick() {{
        this.xo = this.x;
        this.yo = this.y;
        this.zo = this.z;
        if (this.age++ >= this.lifetime) {{
            this.remove();
            return;
        }}
        float progress = (float) this.age / (float) this.lifetime;
        this.alpha = 1.0f - progress * 0.8f;
        this.quadSize = this.baseScale * (1.0f - progress * 0.3f);
        this.setSpriteFromAge(this.spriteSet);
        this.move(this.xd, this.yd, this.zd);
        this.xd *= {friction_value};
        this.yd *= {friction_value};
        this.zd *= {friction_value};
    }}
{light_override}
    // ── ParticleOptions with color data ──────────────────────
    public static class Options implements ParticleOptions {{
        private final float r, g, b, scale;

        public Options(float r, float g, float b, float scale) {{
            this.r = r;
            this.g = g;
            this.b = b;
            this.scale = scale;
        }}

        public float getR() {{ return r; }}
        public float getG() {{ return g; }}
        public float getB() {{ return b; }}
        public float getScale() {{ return scale; }}

        public static final MapCodec<Options> CODEC = RecordCodecBuilder.mapCodec(instance ->
            instance.group(
                Codec.FLOAT.fieldOf("r").forGetter(Options::getR),
                Codec.FLOAT.fieldOf("g").forGetter(Options::getG),
                Codec.FLOAT.fieldOf("b").forGetter(Options::getB),
                Codec.FLOAT.fieldOf("scale").forGetter(Options::getScale)
            ).apply(instance, Options::new)
        );

        public static final StreamCodec<RegistryFriendlyByteBuf, Options> STREAM_CODEC =
            StreamCodec.composite(
                ByteBufCodecs.FLOAT, Options::getR,
                ByteBufCodecs.FLOAT, Options::getG,
                ByteBufCodecs.FLOAT, Options::getB,
                ByteBufCodecs.FLOAT, Options::getScale,
                Options::new
            );

        @Override
        public ParticleType<?> getType() {{
            return ModParticles.{particle_name.upper()}.get();
        }}
    }}

    // ── Custom ParticleType ──────────────────────────────────
    public static class Type extends ParticleType<Options> {{
        public Type(boolean overrideLimiter) {{
            super(overrideLimiter);
        }}

        @Override
        public MapCodec<Options> codec() {{
            return Options.CODEC;
        }}

        @Override
        public StreamCodec<? super RegistryFriendlyByteBuf, Options> streamCodec() {{
            return Options.STREAM_CODEC;
        }}
    }}

    // ── Provider ─────────────────────────────────────────────
    public static class Provider implements ParticleProvider<Options> {{
        private final SpriteSet spriteSet;

        public Provider(SpriteSet spriteSet) {{
            this.spriteSet = spriteSet;
        }}

        @Override
        public Particle createParticle(Options options, ClientLevel level,
                                       double x, double y, double z,
                                       double xSpeed, double ySpeed, double zSpeed) {{
            return new {pascal}Particle(level, x, y, z, xSpeed, ySpeed, zSpeed,
                this.spriteSet, options.getR(), options.getG(), options.getB(), options.getScale());
        }}
    }}
}}
"""


def generate_particle_registration(
    mod_id: str,
    package: str,
    particles: List[dict],
) -> str:
    """Generate ModParticles.java with DeferredRegister for all particle types.

    Each entry in `particles` should have:
      - name: str (snake_case)
      - custom_data: bool (if True, uses custom ParticleType; if False, SimpleParticleType)
      - override_limiter: bool
    """
    pascal_names = []
    registrations = []

    for p in particles:
        name = p["name"]
        pascal = _pascal(name)
        upper = name.upper()
        custom = p.get("custom_data", False)
        override = str(p.get("override_limiter", False)).lower()

        if custom:
            registrations.append(
                f'    public static final DeferredHolder<ParticleType<?>, {pascal}Particle.Type> {upper} =\n'
                f'        PARTICLES.register("{name}", () -> new {pascal}Particle.Type({override}));'
            )
        else:
            registrations.append(
                f'    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> {upper} =\n'
                f'        PARTICLES.register("{name}", () -> new SimpleParticleType({override}));'
            )
        pascal_names.append(pascal)

    reg_lines = "\n\n".join(registrations)

    return f"""package {package}.init;

import net.minecraft.core.particles.ParticleType;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import {package}.particle.*;

public class ModParticles {{
    public static final DeferredRegister<ParticleType<?>> PARTICLES =
        DeferredRegister.create(BuiltInRegistries.PARTICLE_TYPE, "{mod_id}");

{reg_lines}

    public static void register(net.neoforged.bus.api.IEventBus modBus) {{
        PARTICLES.register(modBus);
    }}
}}
"""


def generate_client_events(
    mod_id: str,
    package: str,
    particles: List[dict],
) -> str:
    """Generate ClientEvents.java registering ParticleProviders."""
    registrations = []
    for p in particles:
        name = p["name"]
        pascal = _pascal(name)
        upper = name.upper()
        custom = p.get("custom_data", False)

        if custom:
            registrations.append(
                f"        event.registerSpriteSet(ModParticles.{upper}.get(), {pascal}Particle.Provider::new);"
            )
        else:
            registrations.append(
                f"        event.registerSpriteSet(ModParticles.{upper}.get(), {pascal}Particle.Provider::new);"
            )

    reg_lines = "\n".join(registrations)

    return f"""package {package}.client;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;
import {package}.init.ModParticles;
import {package}.particle.*;

@Mod.EventBusSubscriber(modid = "{mod_id}", bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public class ClientParticleEvents {{

    @SubscribeEvent
    public static void registerParticles(RegisterParticleProvidersEvent event) {{
{reg_lines}
    }}
}}
"""


def generate_particle_json(mod_id: str, particle_name: str, frame_count: int = 4) -> str:
    """Generate the particle JSON definition (assets/modid/particles/name.json)."""
    import json
    textures = [f"{mod_id}:{particle_name}_{i}" for i in range(frame_count)]
    return json.dumps({"textures": textures}, indent=2)
