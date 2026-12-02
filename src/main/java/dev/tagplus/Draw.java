package dev.tagplus;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.OverlayTexture;
import net.minecraft.client.render.VertexConsumer;
import net.minecraft.client.render.command.OrderedRenderCommandQueue;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.RotationAxis;
import org.joml.Matrix4f;

/** Small helpers for drawing textured quads and camera-facing sprites. */
public final class Draw {
    public static final int FULLBRIGHT = 0xF000F0;

    private Draw() {
    }

    /** Quad in the given matrix entry; (x0,y0) is the top-left corner in y-down units. */
    public static void quad(MatrixStack.Entry entry, VertexConsumer vc, float x0, float y0, float x1, float y1,
                            float u0, float v0, float u1, float v1, int argb, int light) {
        Matrix4f m = entry.getPositionMatrix();
        vc.vertex(m, x0, y1, 0).color(argb).texture(u0, v1).overlay(OverlayTexture.DEFAULT_UV).light(light).normal(0, 0, 1);
        vc.vertex(m, x1, y1, 0).color(argb).texture(u1, v1).overlay(OverlayTexture.DEFAULT_UV).light(light).normal(0, 0, 1);
        vc.vertex(m, x1, y0, 0).color(argb).texture(u1, v0).overlay(OverlayTexture.DEFAULT_UV).light(light).normal(0, 0, 1);
        vc.vertex(m, x0, y0, 0).color(argb).texture(u0, v0).overlay(OverlayTexture.DEFAULT_UV).light(light).normal(0, 0, 1);
    }

    /** Camera-facing sprite centred on (x,y,z) relative to the current matrix. size is in blocks. */
    public static void sprite(MatrixStack matrices, OrderedRenderCommandQueue queue, Identifier tex,
                              double x, double y, double z, float size, float rollDeg, int argb) {
        matrices.push();
        matrices.translate(x, y, z);
        matrices.multiply(MinecraftClient.getInstance().gameRenderer.getCamera().getRotation());
        if (rollDeg != 0) {
            matrices.multiply(RotationAxis.POSITIVE_Z.rotationDegrees(rollDeg));
        }
        float h = size / 2;
        queue.submitCustom(matrices, Textures.layer(tex), (entry, vc) ->
                quad(entry, vc, -h, h, h, -h, 0, 0, 1, 1, argb, FULLBRIGHT));
        matrices.pop();
    }
}
