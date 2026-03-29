package kingdom.smp.entity.client;

import net.minecraft.resources.ResourceLocation;
import kingdom.smp.entity.DarkKnightEntity;
import software.bernie.geckolib.model.GeoModel;

public class DarkKnightModel extends GeoModel<DarkKnightEntity> {

    private static final ResourceLocation MODEL =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "geo/dark_knight.geo.json");
    private static final ResourceLocation TEXTURE =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "textures/entity/dark_knight.png");
    private static final ResourceLocation ANIMATION =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "animations/dark_knight.animation.json");

    @Override
    public ResourceLocation getModelResource(DarkKnightEntity entity) {
        return MODEL;
    }

    @Override
    public ResourceLocation getTextureResource(DarkKnightEntity entity) {
        return TEXTURE;
    }

    @Override
    public ResourceLocation getAnimationResource(DarkKnightEntity entity) {
        return ANIMATION;
    }
}
