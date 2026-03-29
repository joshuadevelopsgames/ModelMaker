package kingdom.smp.entity.client;

import net.minecraft.client.renderer.entity.EntityRendererProvider;
import kingdom.smp.entity.ArcaneInvokerEntity;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class ArcaneInvokerRenderer extends GeoEntityRenderer<ArcaneInvokerEntity> {

    public ArcaneInvokerRenderer(EntityRendererProvider.Context context) {
        super(context, new ArcaneInvokerModel());
        this.shadowRadius = 0.5f;
    }
}
