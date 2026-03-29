package kingdom.smp.entity.client;

import net.minecraft.client.renderer.entity.EntityRendererProvider;
import kingdom.smp.entity.ArcaneMageEntity;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class ArcaneMageRenderer extends GeoEntityRenderer<ArcaneMageEntity> {

    public ArcaneMageRenderer(EntityRendererProvider.Context context) {
        super(context, new ArcaneMageModel());
        this.shadowRadius = 0.5f;
    }
}
