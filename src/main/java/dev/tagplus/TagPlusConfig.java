package dev.tagplus;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import net.fabricmc.loader.api.FabricLoader;

import java.io.IOException;
import java.io.Reader;
import java.io.Writer;
import java.nio.file.Files;
import java.nio.file.Path;

/** User settings, edited from the H screen and stored in config/tagplus.json. */
public final class TagPlusConfig {
    public static final String[] EFFECTS = {"fire", "water", "soul_fire", "lightning", "magic"};

    /** Index into {@link PetModels#ORDER}, or -1 for no pet. */
    public int pet = -1;
    /** Index into {@link #EFFECTS}, or -1 for no effect. */
    public int effect = -1;
    public boolean hud = true;
    public boolean cracks = true;

    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();
    private static final Path FILE = FabricLoader.getInstance().getConfigDir().resolve("tagplus.json");
    private static TagPlusConfig instance = new TagPlusConfig();

    public static TagPlusConfig get() {
        return instance;
    }

    public static void load() {
        if (!Files.exists(FILE)) {
            return;
        }
        try (Reader r = Files.newBufferedReader(FILE)) {
            TagPlusConfig c = GSON.fromJson(r, TagPlusConfig.class);
            if (c != null) {
                c.pet = Math.max(-1, Math.min(c.pet, PetModels.ORDER.size() - 1));
                c.effect = Math.max(-1, Math.min(c.effect, EFFECTS.length - 1));
                instance = c;
            }
        } catch (IOException | RuntimeException e) {
            TagPlusClient.LOGGER.warn("Could not read {}, using defaults", FILE, e);
        }
    }

    public static void save() {
        try (Writer w = Files.newBufferedWriter(FILE)) {
            GSON.toJson(instance, w);
        } catch (IOException e) {
            TagPlusClient.LOGGER.warn("Could not write {}", FILE, e);
        }
    }
}
