package kingdom.smp.entity.client;

import net.minecraft.resources.ResourceLocation;
import kingdom.smp.entity.FrostZombieEntity;
import software.bernie.geckolib.model.GeoModel;

public class FrostZombieModel extends GeoModel<FrostZombieEntity> {

    private static final ResourceLocation MODEL =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "geo/frost_zombie.geo.json");
    private static final ResourceLocation TEXTURE =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "textures/entity/frost_zombie.png");
    private static final ResourceLocation ANIMATION =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "animations/frost_zombie.animation.json");

    @Override
    public ResourceLocation getModelResource(FrostZombieEntity entity) {
        return MODEL;
    }

    @Override
    public ResourceLocation getTextureResource(FrostZombieEntity entity) {
        return TEXTURE;
    }

    @Override
    public ResourceLocation getAnimationResource(FrostZombieEntity entity) {
        return ANIMATION;
    }
}
