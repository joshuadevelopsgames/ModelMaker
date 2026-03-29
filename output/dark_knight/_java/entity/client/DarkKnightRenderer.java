package kingdom.smp.entity.client;

import net.minecraft.client.renderer.entity.EntityRendererProvider;
import kingdom.smp.entity.DarkKnightEntity;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class DarkKnightRenderer extends GeoEntityRenderer<DarkKnightEntity> {

    public DarkKnightRenderer(EntityRendererProvider.Context context) {
        super(context, new DarkKnightModel());
        this.shadowRadius = 0.5f;
    }
}
