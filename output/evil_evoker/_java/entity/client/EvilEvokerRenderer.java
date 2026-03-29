package kingdom.smp.entity.client;

import net.minecraft.client.renderer.entity.EntityRendererProvider;
import kingdom.smp.entity.EvilEvokerEntity;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class EvilEvokerRenderer extends GeoEntityRenderer<EvilEvokerEntity> {

    public EvilEvokerRenderer(EntityRendererProvider.Context context) {
        super(context, new EvilEvokerModel());
        this.shadowRadius = 0.5f;
    }
}
