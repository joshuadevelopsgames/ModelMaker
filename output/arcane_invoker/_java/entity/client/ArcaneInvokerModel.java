package kingdom.smp.entity.client;

import net.minecraft.resources.ResourceLocation;
import kingdom.smp.entity.ArcaneInvokerEntity;
import software.bernie.geckolib.model.GeoModel;

public class ArcaneInvokerModel extends GeoModel<ArcaneInvokerEntity> {

    private static final ResourceLocation MODEL =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "geo/arcane_invoker.geo.json");
    private static final ResourceLocation TEXTURE =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "textures/entity/arcane_invoker.png");
    private static final ResourceLocation ANIMATION =
        ResourceLocation.fromNamespaceAndPath("kingdom20", "animations/arcane_invoker.animation.json");

    @Override
    public ResourceLocation getModelResource(ArcaneInvokerEntity entity) {
        return MODEL;
    }

    @Override
    public ResourceLocation getTextureResource(ArcaneInvokerEntity entity) {
        return TEXTURE;
    }

    @Override
    public ResourceLocation getAnimationResource(ArcaneInvokerEntity entity) {
        return ANIMATION;
    }
}
