package kingdom.smp.entity.client;

import net.minecraft.client.renderer.entity.EntityRendererProvider;
import kingdom.smp.entity.ViewerZombieEntity;
import software.bernie.geckolib.renderer.GeoEntityRenderer;

public class ViewerZombieRenderer extends GeoEntityRenderer<ViewerZombieEntity> {

    public ViewerZombieRenderer(EntityRendererProvider.Context context) {
        super(context, new ViewerZombieModel());
        this.shadowRadius = 0.5f;
    }
}
