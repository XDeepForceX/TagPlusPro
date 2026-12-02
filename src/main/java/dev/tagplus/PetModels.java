package dev.tagplus;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import net.minecraft.client.model.ModelData;
import net.minecraft.client.model.ModelPart;
import net.minecraft.client.model.ModelPartBuilder;
import net.minecraft.client.model.ModelPartData;
import net.minecraft.client.model.ModelTransform;
import net.minecraft.client.model.TexturedModelData;
import net.minecraft.resource.ResourceManager;
import net.minecraft.util.Identifier;

import java.io.Reader;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Builds the 13 pet models from assets/tagplus/textures/pets/pets.json, which the texture generator
 * writes from the same box + UV tables it paints with, so model and texture cannot drift apart.
 *
 * pets.json is in "model texels" (1/32 block). Coordinates there are y-up; vanilla model space is
 * y-down, so y is negated here and the renderer flips with scale(-1,-1,1) like vanilla entities.
 */
public final class PetModels {
    public static List<String> ORDER = new ArrayList<>(List.of("cat", "dog", "ghost", "mini_dragon", "fox",
            "axolotl", "slime", "allay", "mini_creeper", "owl", "bat", "bee", "mini_golem"));
    /** World size of one model texel. */
    public static final float TEXEL = 1.0F / 32.0F;

    private static final Map<String, Pet> PETS = new HashMap<>();

    public record Pet(ModelPart root, Map<String, ModelPart> groups) {
    }

    private PetModels() {
    }

    public static Pet get(int index) {
        if (index < 0 || index >= ORDER.size()) {
            return null;
        }
        return PETS.get(ORDER.get(index));
    }

    public static void reload(ResourceManager manager) {
        PETS.clear();
        Identifier id = Identifier.of("tagplus", "textures/pets/pets.json");
        try (Reader r = manager.getResource(id).orElseThrow().getReader()) {
            JsonObject root = JsonParser.parseReader(r).getAsJsonObject();
            int tex = root.get("texture_size").getAsInt();
            List<String> order = new ArrayList<>();
            for (JsonElement e : root.getAsJsonArray("order")) {
                order.add(e.getAsString());
            }
            ORDER = Collections.unmodifiableList(order);
            JsonObject pets = root.getAsJsonObject("pets");
            for (String name : order) {
                PETS.put(name, build(pets.getAsJsonObject(name), tex));
            }
        } catch (Exception e) {
            TagPlusClient.LOGGER.error("Could not load pet models", e);
        }
    }

    private static Pet build(JsonObject pet, int tex) {
        ModelData data = new ModelData();
        ModelPartData rootData = data.getRoot();
        Map<String, float[]> pivots = new HashMap<>();
        Map<String, ModelPartBuilder> builders = new HashMap<>();
        for (Map.Entry<String, JsonElement> g : pet.getAsJsonObject("groups").entrySet()) {
            JsonArray p = g.getValue().getAsJsonArray();
            pivots.put(g.getKey(), new float[]{p.get(0).getAsFloat(), p.get(1).getAsFloat(), p.get(2).getAsFloat()});
            builders.put(g.getKey(), ModelPartBuilder.create());
        }
        for (JsonElement be : pet.getAsJsonArray("boxes")) {
            JsonObject b = be.getAsJsonObject();
            float[] pv = pivots.get(b.get("group").getAsString());
            JsonArray uv = b.getAsJsonArray("uv");
            JsonArray pos = b.getAsJsonArray("pos");
            JsonArray size = b.getAsJsonArray("size");
            float w = size.get(0).getAsFloat(), h = size.get(1).getAsFloat(), d = size.get(2).getAsFloat();
            float x = pos.get(0).getAsFloat() - pv[0];
            float y = -(pos.get(1).getAsFloat() + h) + pv[1];
            float z = pos.get(2).getAsFloat() - pv[2];
            builders.get(b.get("group").getAsString())
                    .uv(uv.get(0).getAsInt(), uv.get(1).getAsInt()).cuboid(x, y, z, w, h, d);
        }
        for (Map.Entry<String, float[]> g : pivots.entrySet()) {
            float[] p = g.getValue();
            rootData.addChild(g.getKey(), builders.get(g.getKey()), ModelTransform.pivot(p[0], -p[1], p[2]));
        }
        ModelPart root = TexturedModelData.of(data, tex, tex).createModel();
        Map<String, ModelPart> groups = new HashMap<>();
        for (String name : pivots.keySet()) {
            groups.put(name, root.getChild(name));
        }
        return new Pet(root, groups);
    }
}
