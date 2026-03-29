package kingdom.smp.entity.client;

import net.minecraft.resources.ResourceLocation;
import kingdom.smp.entity.ViewerZombieEntity;
import software.bernie.geckolib.model.GeoModel;

public class ViewerZombieModel extends GeoModel<ViewerZombieEntity> {

    private static final ResourceLocation MODEL =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "geo/viewer_zombie.geo.json");
    private static final ResourceLocation TEXTURE =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "textures/entity/viewer_zombie.png");
    private static final ResourceLocation ANIMATION =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "animations/viewer_zombie.animation.json");

    @Override
    public ResourceLocation getModelResource(ViewerZombieEntity entity) {
        return MODEL;
    }

    @Override
    public ResourceLocation getTextureResource(ViewerZombieEntity entity) {
        return TEXTURE;
    }

    @Override
    public ResourceLocation getAnimationResource(ViewerZombieEntity entity) {
        return ANIMATION;
    }
}
