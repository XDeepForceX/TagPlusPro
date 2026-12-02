package dev.tagplus;

import net.minecraft.client.model.Dilation;
import net.minecraft.client.model.ModelData;
import net.minecraft.client.model.TexturedModelData;
import net.minecraft.client.render.OverlayTexture;
import net.minecraft.client.render.command.OrderedRenderCommandQueue;
import net.minecraft.client.render.entity.feature.FeatureRenderer;
import net.minecraft.client.render.entity.feature.FeatureRendererContext;
import net.minecraft.client.render.entity.model.BipedEntityModel;
import net.minecraft.client.render.entity.model.PlayerEntityModel;
import net.minecraft.client.render.entity.state.BipedEntityRenderState;
import net.minecraft.client.render.entity.state.PlayerEntityRenderState;
import net.minecraft.client.util.math.MatrixStack;

/**
 * Draws the armor_crack_N overlay over worn armor.
 */
public class CrackLayer extends FeatureRenderer<PlayerEntityRenderState, PlayerEntityModel> {
    private final BipedEntityModel<BipedEntityRenderState> outer = model(1.02F);
    private final BipedEntityModel<BipedEntityRenderState> inner = model(0.52F);

    @SuppressWarnings({"unchecked", "rawtypes"})
    public CrackLayer(FeatureRendererContext context) {
        super(context);
    }

    private static BipedEntityModel<BipedEntityRenderState> model(float dilation) {
        ModelData data = BipedEntityModel.getModelData(new Dilation(dilation), 0.0F);
        return new BipedEntityModel<>(TexturedModelData.of(data, 64, 64).createModel());
    }

    @Override
    public void render(MatrixStack matrices, OrderedRenderCommandQueue queue, int light,
                       PlayerEntityRenderState state, float limbAngle, float limbDistance) {
        if (!TagPlusConfig.get().cracks) {
            return;
        }
        TagPlusStateAccess s = (TagPlusStateAccess) state;
        draw(matrices, queue, light, state, outer, s.tagplus$stage(0), Part.HEAD);
        draw(matrices, queue, light, state, outer, s.tagplus$stage(1), Part.CHEST);
        draw(matrices, queue, light, state, inner, s.tagplus$stage(2), Part.LEGS);
        draw(matrices, queue, light, state, outer, s.tagplus$stage(3), Part.FEET);
    }

    private enum Part { HEAD, CHEST, LEGS, FEET }

    private void draw(MatrixStack matrices, OrderedRenderCommandQueue queue, int light, PlayerEntityRenderState state,
                      BipedEntityModel<BipedEntityRenderState> m, int stage, Part part) {
        if (stage < 1) {
            return;
        }
        m.setAngles(state);
        boolean head = part == Part.HEAD, chest = part == Part.CHEST, legs = part == Part.LEGS || part == Part.FEET;
        m.head.visible = head;
        m.hat.visible = false;
        m.body.visible = chest;
        m.rightArm.visible = chest;
        m.leftArm.visible = chest;
        m.rightLeg.visible = legs;
        m.leftLeg.visible = legs;
        queue.submitModel(m, state, matrices, Textures.layer(Textures.crack(Math.min(stage, 9))),
                light, OverlayTexture.DEFAULT_UV, 0, null);
    }
}
