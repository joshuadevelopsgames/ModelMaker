package kingdom.smp.init;

import net.minecraft.core.particles.ParticleType;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraft.core.registries.BuiltInRegistries;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import kingdom.smp.particle.*;

public class ModParticles {
    public static final DeferredRegister<ParticleType<?>> PARTICLES =
        DeferredRegister.create(BuiltInRegistries.PARTICLE_TYPE, "kingdom20");

    public static final DeferredHolder<ParticleType<?>, SimpleParticleType> SOUL_WISP =
        PARTICLES.register("soul_wisp", () -> new SimpleParticleType(false));

    public static void register(net.neoforged.bus.api.IEventBus modBus) {
        PARTICLES.register(modBus);
    }
}
