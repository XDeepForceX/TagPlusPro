package dev.tagplus;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.font.TextRenderer;
import net.minecraft.client.render.OverlayTexture;
import net.minecraft.client.render.command.OrderedRenderCommandQueue;
import net.minecraft.client.render.entity.state.PlayerEntityRenderState;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.RotationAxis;

/** Overhead glass-and-metal plate (name, health, ping), plus local-player effects and shoulder pet. */
public final class HudNametagRenderer {
    private static final int WHITE = 0xFFFFFFFF;

    private HudNametagRenderer() {
    }

    public static void render(PlayerEntityRenderState state, MatrixStack matrices, OrderedRenderCommandQueue queue, int light) {
        TagPlusStateAccess s = (TagPlusStateAccess) state;
        TagPlusConfig cfg = TagPlusConfig.get();
        MinecraftClient mc = MinecraftClient.getInstance();
        boolean local = s.tagplus$isLocal();
        boolean firstPerson = local && mc.options.getPerspective().isFirstPerson();

        if (local && cfg.effect >= 0 && !firstPerson) {
            renderEffect(cfg.effect, state, matrices, queue);
        }
        if (local && cfg.pet >= 0 && !firstPerson) {
            renderPet(cfg.pet, state, matrices, queue, light);
        }
        if (cfg.hud && !firstPerson && !state.invisibleToPlayer) {
            renderPlate(state, s, matrices, queue);
        }
    }

    // ------------------------------------------------------------------ plate
    private static void renderPlate(PlayerEntityRenderState state, TagPlusStateAccess s, MatrixStack matrices, OrderedRenderCommandQueue queue) {
        TextRenderer font = MinecraftClient.getInstance().textRenderer;
        Text name = state.displayName != null ? state.displayName : Text.empty();
        int hp = s.tagplus$health();
        int ping = s.tagplus$ping();
        String hpText = Integer.toString(hp);
        String pingText = ping > 0 ? ping + "ms" : "";

        float nameW = font.getWidth(name);
        float rowW = 9 + 2 + font.getWidth(hpText) + (ping > 0 ? 8 + 8 + 2 + font.getWidth(pingText) : 0);
        float inner = Math.max(nameW, rowW);
        float h = 28;
        float cap = h * 0.25F;
        float w = Math.max(inner + 2 * cap + 4, h * 1.5F);

        matrices.push();
        matrices.translate(0, state.standingEyeHeight + 0.85F, 0);
        matrices.multiply(MinecraftClient.getInstance().gameRenderer.getCamera().getRotation());
        float sc = 0.022F;
        matrices.scale(sc, -sc, sc);
        if (state.isInSneakingPose) {
            matrices.translate(0, 4, 0);
        }

        float x0 = -w / 2, y0 = -h;
        queue.submitCustom(matrices, Textures.layer(Textures.FRAME), (entry, vc) -> {
            Draw.quad(entry, vc, x0, y0, x0 + cap, y0 + h, 0, 0, 0.25F, 1, WHITE, Draw.FULLBRIGHT);
            Draw.quad(entry, vc, x0 + cap, y0, -x0 - cap, y0 + h, 0.25F, 0, 0.75F, 1, WHITE, Draw.FULLBRIGHT);
            Draw.quad(entry, vc, -x0 - cap, y0, -x0, y0 + h, 0.75F, 0, 1, 1, WHITE, Draw.FULLBRIGHT);
        });

        matrices.translate(0, 0, -0.05F);
        float nameY = y0 + 6;
        drawText(name, -nameW / 2, nameY, 0xFFFFFFFF, matrices, queue);

        float rowY = y0 + 16;
        float rx = -rowW / 2;
        float heartX = rx;
        queue.submitCustom(matrices, Textures.layer(Textures.HEART), (entry, vc) ->
                Draw.quad(entry, vc, heartX, rowY, heartX + 9, rowY + 9, 0, 0, 1, 1, WHITE, Draw.FULLBRIGHT));
        rx += 11;
        drawText(Text.literal(hpText), rx, rowY + 1, 0xFFFFFFFF, matrices, queue);
        rx += font.getWidth(hpText) + 8;
        if (ping > 0) {
            int bars = ping < 80 ? 4 : ping < 150 ? 3 : ping < 250 ? 2 : 1;
            float pingX = rx;
            queue.submitCustom(matrices, Textures.layer(Textures.PING_OFF), (entry, vc) ->
                    Draw.quad(entry, vc, pingX, rowY, pingX + 8, rowY + 8, 0, 0, 1, 1, WHITE, Draw.FULLBRIGHT));
            float u1 = (6 + 14 * (bars - 1) + 10) / 64F;
            queue.submitCustom(matrices, Textures.layer(Textures.PING_ON), (entry, vc) ->
                    Draw.quad(entry, vc, pingX, rowY, pingX + 8 * u1, rowY + 8, 0, 0, u1, 1, WHITE, Draw.FULLBRIGHT));
            drawText(Text.literal(pingText), rx + 10, rowY + 1, 0xFFCFE8FF, matrices, queue);
        }
        matrices.pop();
    }

    private static void drawText(Text t, float x, float y, int color, MatrixStack matrices, OrderedRenderCommandQueue queue) {
        queue.submitText(matrices, x, y, t.asOrderedText(), false,
                TextRenderer.TextLayerType.NORMAL, Draw.FULLBRIGHT, color, 0, 0);
    }

    // ------------------------------------------------------------------ effects
    private static void renderEffect(int effect, PlayerEntityRenderState state, MatrixStack matrices, OrderedRenderCommandQueue queue) {
        float t = state.age;
        float body = state.standingEyeHeight + 0.2F;
        String id = TagPlusConfig.EFFECTS[effect];
        switch (id) {
            case "fire" -> {
                ring(matrices, queue, Textures.FIRE_FLAME, t, 6, 0.55F, body, 0.55F, 0.07F, 0.0F, true);
                rise(matrices, queue, Textures.FIRE_EMBER, t, 7, 0.5F, body + 0.2F, 0.18F);
            }
            case "soul_fire" -> {
                ring(matrices, queue, Textures.SOUL_FIRE, t, 6, 0.55F, body, 0.55F, 0.07F, 0.0F, true);
                rise(matrices, queue, Textures.SOUL_FIRE, t + 3, 4, 0.5F, body + 0.2F, 0.14F);
            }
            case "water" -> {
                fall(matrices, queue, Textures.WATER_DROPLET, t, 8, 0.55F, body + 0.4F, 0.2F);
                rise(matrices, queue, Textures.WATER_BUBBLE, t, 6, 0.5F, body, 0.2F);
            }
            case "lightning" -> {
                int flick = (int) (t * 1.5F);
                for (int i = 0; i < 4; i++) {
                    double a = (flick * 2.399963 + i * 1.5708);
                    if (((flick + i) % 3) == 0) {
                        continue;
                    }
                    Draw.sprite(matrices, queue, Textures.LIGHTNING, Math.cos(a) * 0.6, 0.9 + (i % 2) * 0.35, Math.sin(a) * 0.6,
                            0.9F, (flick * 37 + i * 91) % 360, WHITE);
                }
            }
            case "magic" -> {
                ring(matrices, queue, Textures.MAGIC, t, 3, 0.7F, 0.25F, 0.5F, 0.0F, 1.0F, false);
                ring(matrices, queue, Textures.MAGIC, -t * 0.8F, 3, 0.55F, 1.0F, 0.4F, 0.0F, 1.0F, false);
                rise(matrices, queue, Textures.MAGIC, t, 4, 0.45F, body, 0.15F);
            }
            default -> {
            }
        }
    }

    private static void ring(MatrixStack m, OrderedRenderCommandQueue queue, Identifier tex, float t, int n, float radius,
                             float y, float size, float bob, float spin, boolean flicker) {
        for (int i = 0; i < n; i++) {
            double a = t * 0.08 + i * (Math.PI * 2 / n);
            float sz = size * (flicker ? 0.85F + 0.25F * (float) Math.sin(t * 0.5 + i * 2.1) : 1.0F);
            Draw.sprite(m, queue, tex, Math.cos(a) * radius, y + bob * Math.sin(t * 0.3 + i), Math.sin(a) * radius, sz, spin * t * 3, WHITE);
        }
    }

    private static void rise(MatrixStack m, OrderedRenderCommandQueue queue, Identifier tex, float t, int n, float radius, float y0, float size) {
        for (int i = 0; i < n; i++) {
            float life = ((t * 0.02F + i / (float) n) % 1.0F);
            double a = i * 2.399963 + life * 2.0;
            Draw.sprite(m, queue, tex, Math.cos(a) * radius * (0.6 + 0.5 * life), y0 - 0.5 + life * 1.1, Math.sin(a) * radius * (0.6 + 0.5 * life),
                    size * (1.0F - 0.5F * life), 0, WHITE);
        }
    }

    private static void fall(MatrixStack m, OrderedRenderCommandQueue queue, Identifier tex, float t, int n, float radius, float y0, float size) {
        for (int i = 0; i < n; i++) {
            float life = ((t * 0.025F + i / (float) n) % 1.0F);
            double a = i * 2.399963;
            Draw.sprite(m, queue, tex, Math.cos(a) * radius, y0 - life * 1.3, Math.sin(a) * radius, size, 0, WHITE);
        }
    }

    // ------------------------------------------------------------------ pets
    private static void renderPet(int index, PlayerEntityRenderState state, MatrixStack matrices, OrderedRenderCommandQueue queue, int light) {
        PetModels.Pet pet = PetModels.get(index);
        if (pet == null) {
            return;
        }
        String id = PetModels.ORDER.get(index);
        float t = state.age;
        matrices.push();
        matrices.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(180.0F - state.bodyYaw));
        float shoulderY = state.isInSneakingPose ? 1.30F : 1.45F;
        matrices.translate(0.38, shoulderY + 0.02 * Math.sin(t * 0.15), 0.0);
        matrices.scale(-PetModels.TEXEL, -PetModels.TEXEL, PetModels.TEXEL);

        for (var e : pet.groups().entrySet()) {
            var part = e.getValue();
            part.resetTransform();
            String g = e.getKey();
            if (g.startsWith("wing")) {
                float flap = (float) Math.sin(t * 0.9) * 0.5F;
                part.roll = g.endsWith("_l") ? flap : -flap;
            } else if (g.equals("tail")) {
                part.yaw = (float) Math.sin(t * 0.2) * 0.25F;
            } else if (g.equals("head")) {
                part.pitch = (float) Math.sin(t * 0.1) * 0.05F;
            }
        }
        queue.submitModelPart(pet.root(), matrices, Textures.layer(Textures.pet(id)), light, OverlayTexture.DEFAULT_UV, null);
        matrices.pop();
    }
}
