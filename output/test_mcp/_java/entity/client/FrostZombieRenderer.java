package kingdom.smp.entity.client;

import net.minecraft.client.renderer.entity.EntityRendererProvider;
import kingdom.smp.entity.FrostZombieEntity;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class FrostZombieRenderer extends GeoEntityRenderer<FrostZombieEntity> {

    public FrostZombieRenderer(EntityRendererProvider.Context context) {
        super(context, new FrostZombieModel());
        this.shadowRadius = 0.5f;
    }
}
