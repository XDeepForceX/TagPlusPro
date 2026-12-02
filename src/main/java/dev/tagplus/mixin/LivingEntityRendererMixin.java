package dev.tagplus.mixin;

import dev.tagplus.HudNametagRenderer;
import dev.tagplus.TagPlusStateAccess;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.network.AbstractClientPlayerEntity;
import net.minecraft.client.network.PlayerListEntry;
import net.minecraft.client.render.command.OrderedRenderCommandQueue;
import net.minecraft.client.render.entity.LivingEntityRenderer;
import net.minecraft.client.render.entity.state.LivingEntityRenderState;
import net.minecraft.client.render.entity.state.PlayerEntityRenderState;
import net.minecraft.client.render.state.CameraRenderState;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.entity.EquipmentSlot;
import net.minecraft.entity.LivingEntity;
import net.minecraft.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(LivingEntityRenderer.class)
public abstract class LivingEntityRendererMixin {
    private static final EquipmentSlot[] ARMOR = {EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};

    @Inject(method = "updateRenderState(Lnet/minecraft/entity/LivingEntity;Lnet/minecraft/client/render/entity/state/LivingEntityRenderState;F)V", at = @At("TAIL"))
    private void tagplus$collect(LivingEntity entity, LivingEntityRenderState state, float tickDelta, CallbackInfo ci) {
        if (!(entity instanceof AbstractClientPlayerEntity player) || !(state instanceof PlayerEntityRenderState)) {
            return;
        }
        MinecraftClient mc = MinecraftClient.getInstance();
        int ping = 0;
        if (mc.getNetworkHandler() != null) {
            PlayerListEntry entry = mc.getNetworkHandler().getPlayerListEntry(player.getUuid());
            if (entry != null) {
                ping = entry.getLatency();
            }
        }
        int[] stage = new int[4];
        for (int i = 0; i < 4; i++) {
            ItemStack stack = player.getEquippedStack(ARMOR[i]);
            if (!stack.isEmpty() && stack.isDamageable() && stack.getMaxDamage() > 0) {
                stage[i] = Math.min(9, (int) (10.0F * stack.getDamage() / stack.getMaxDamage()));
            }
        }
        ((TagPlusStateAccess) state).tagplus$set(player == mc.player, Math.round(player.getHealth()),
                Math.round(player.getMaxHealth()), ping, stage[0], stage[1], stage[2], stage[3]);
    }

    @Inject(method = "render(Lnet/minecraft/client/render/entity/state/LivingEntityRenderState;Lnet/minecraft/client/util/math/MatrixStack;Lnet/minecraft/client/render/command/OrderedRenderCommandQueue;Lnet/minecraft/client/render/state/CameraRenderState;)V", at = @At("TAIL"))
    private void tagplus$hud(LivingEntityRenderState state, MatrixStack matrices, OrderedRenderCommandQueue queue, CameraRenderState cameraState, CallbackInfo ci) {
        if (state instanceof PlayerEntityRenderState playerState) {
            HudNametagRenderer.render(playerState, matrices, queue, playerState.light);
        }
    }
}
