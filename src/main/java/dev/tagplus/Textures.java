package dev.tagplus;

import net.minecraft.client.render.RenderLayer;
import net.minecraft.util.Identifier;

/**
 * Texture identifiers and render layers.
 * Every PNG ships with a .png.mcmeta ({"texture":{"blur":true,"clamp":true}}) for linear filtering.
 */
public final class Textures {
    public static final Identifier FRAME = tex("hud/nametag_frame");
    public static final Identifier HEART = tex("hud/heart");
    public static final Identifier HEART_EMPTY = tex("hud/heart_empty");
    public static final Identifier PING_ON = tex("hud/ping_bars");
    public static final Identifier PING_OFF = tex("hud/ping_bars_off");

    public static final Identifier FIRE_FLAME = tex("fx/fire_flame");
    public static final Identifier FIRE_EMBER = tex("fx/fire_ember");
    public static final Identifier SOUL_FIRE = tex("fx/soul_fire");
    public static final Identifier WATER_DROPLET = tex("fx/water_droplet");
    public static final Identifier WATER_BUBBLE = tex("fx/water_bubble");
    public static final Identifier LIGHTNING = tex("fx/lightning_arc");
    public static final Identifier MAGIC = tex("fx/magic_aura");

    private Textures() {
    }

    private static Identifier tex(String path) {
        return Identifier.of("tagplus", "textures/" + path + ".png");
    }

    public static Identifier pet(String id) {
        return tex("pets/" + id);
    }

    public static Identifier crack(int stage) {
        return tex("armor/armor_crack_" + stage);
    }

    public static void reset() {
    }

    public static RenderLayer layer(Identifier id) {
        return RenderLayer.getEntityTranslucent(id);
    }
}
