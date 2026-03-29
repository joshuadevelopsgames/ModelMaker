package kingdom.smp.client;

import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.RegisterParticleProvidersEvent;
import kingdom.smp.init.ModParticles;
import kingdom.smp.particle.*;

@Mod.EventBusSubscriber(modid = "kingdom20", bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public class ClientParticleEvents {

    @SubscribeEvent
    public static void registerParticles(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(ModParticles.ARCANE_DUST.get(), ArcaneDustParticle.Provider::new);
        event.registerSpriteSet(ModParticles.FIRE_SPARK.get(), FireSparkParticle.Provider::new);
    }
}
