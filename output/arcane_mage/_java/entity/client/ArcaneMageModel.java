package kingdom.smp.entity.client;

import net.minecraft.resources.ResourceLocation;
import kingdom.smp.entity.ArcaneMageEntity;
import software.bernie.geckolib.model.GeoModel;

public class ArcaneMageModel extends GeoModel<ArcaneMageEntity> {

    private static final ResourceLocation MODEL =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "geo/arcane_mage.geo.json");
    private static final ResourceLocation TEXTURE =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "textures/entity/arcane_mage.png");
    private static final ResourceLocation ANIMATION =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "animations/arcane_mage.animation.json");

    @Override
    public ResourceLocation getModelResource(ArcaneMageEntity entity) {
        return MODEL;
    }

    @Override
    public ResourceLocation getTextureResource(ArcaneMageEntity entity) {
        return TEXTURE;
    }

    @Override
    public ResourceLocation getAnimationResource(ArcaneMageEntity entity) {
        return ANIMATION;
    }
}
