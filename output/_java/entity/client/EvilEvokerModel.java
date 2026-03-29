package kingdom.smp.entity.client;

import net.minecraft.resources.ResourceLocation;
import kingdom.smp.entity.EvilEvokerEntity;
import software.bernie.geckolib.model.GeoModel;

public class EvilEvokerModel extends GeoModel<EvilEvokerEntity> {

    private static final ResourceLocation MODEL =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "geo/evil_evoker.geo.json");
    private static final ResourceLocation TEXTURE =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "textures/entity/evil_evoker.png");
    private static final ResourceLocation ANIMATION =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "animations/evil_evoker.animation.json");

    @Override
    public ResourceLocation getModelResource(EvilEvokerEntity entity) {
        return MODEL;
    }

    @Override
    public ResourceLocation getTextureResource(EvilEvokerEntity entity) {
        return TEXTURE;
    }

    @Override
    public ResourceLocation getAnimationResource(EvilEvokerEntity entity) {
        return ANIMATION;
    }
}
