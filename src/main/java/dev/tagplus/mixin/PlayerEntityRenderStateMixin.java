package dev.tagplus.mixin;

import dev.tagplus.TagPlusStateAccess;
import net.minecraft.client.render.entity.state.PlayerEntityRenderState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

@Mixin(PlayerEntityRenderState.class)
public class PlayerEntityRenderStateMixin implements TagPlusStateAccess {
    @Unique
    private boolean tagplus$local;
    @Unique
    private int tagplus$health;
    @Unique
    private int tagplus$maxHealth = 20;
    @Unique
    private int tagplus$ping;
    @Unique
    private final int[] tagplus$stages = new int[4];

    @Override
    public void tagplus$set(boolean local, int health, int maxHealth, int ping, int head, int chest, int legs, int feet) {
        this.tagplus$local = local;
        this.tagplus$health = health;
        this.tagplus$maxHealth = maxHealth;
        this.tagplus$ping = ping;
        this.tagplus$stages[0] = head;
        this.tagplus$stages[1] = chest;
        this.tagplus$stages[2] = legs;
        this.tagplus$stages[3] = feet;
    }

    @Override
    public boolean tagplus$isLocal() {
        return tagplus$local;
    }

    @Override
    public int tagplus$health() {
        return tagplus$health;
    }

    @Override
    public int tagplus$maxHealth() {
        return tagplus$maxHealth;
    }

    @Override
    public int tagplus$ping() {
        return tagplus$ping;
    }

    @Override
    public int tagplus$stage(int slot) {
        return tagplus$stages[slot];
    }
}
