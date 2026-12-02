package dev.tagplus;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keybinding.v1.KeyBindingHelper;
import net.fabricmc.fabric.api.client.rendering.v1.LivingEntityFeatureRendererRegistrationCallback;
import net.fabricmc.fabric.api.resource.ResourceManagerHelper;
import net.fabricmc.fabric.api.resource.SimpleSynchronousResourceReloadListener;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.option.KeyBinding;
import net.minecraft.client.render.entity.PlayerEntityRenderer;
import net.minecraft.client.util.InputUtil;
import net.minecraft.resource.ResourceManager;
import net.minecraft.resource.ResourceType;
import net.minecraft.util.Identifier;
import org.lwjgl.glfw.GLFW;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public class TagPlusClient implements ClientModInitializer {
    public static final Logger LOGGER = LoggerFactory.getLogger("tagplus");

    private static final KeyBinding.Category TAGPLUS_CATEGORY =
            KeyBinding.Category.create(Identifier.of("tagplus", "main"));
    private static KeyBinding settingsKey;

    @Override
    public void onInitializeClient() {
        TagPlusConfig.load();

        // Press H to open the settings popup (rebindable under Controls > TagPlus).
        settingsKey = KeyBindingHelper.registerKeyBinding(new KeyBinding(
                "key.tagplus.settings", InputUtil.Type.KEYSYM, GLFW.GLFW_KEY_H, TAGPLUS_CATEGORY));
        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            while (settingsKey.wasPressed()) {
                if (client.currentScreen == null && client.player != null) {
                    client.setScreen(new SettingsScreen());
                }
            }
        });

        // Armor crack overlay on every player.
        LivingEntityFeatureRendererRegistrationCallback.EVENT.register((entityType, renderer, helper, context) -> {
            if (renderer instanceof PlayerEntityRenderer playerRenderer) {
                @SuppressWarnings({"unchecked", "rawtypes"})
                var layer = new CrackLayer((net.minecraft.client.render.entity.feature.FeatureRendererContext) playerRenderer);
                helper.register(layer);
            }
        });

        // Rebuild pet models after every resource reload.
        ResourceManagerHelper.get(ResourceType.CLIENT_RESOURCES).registerReloadListener(
                new SimpleSynchronousResourceReloadListener() {
                    @Override
                    public Identifier getFabricId() {
                        return Identifier.of("tagplus", "reload");
                    }

                    @Override
                    public void reload(ResourceManager manager) {
                        Textures.reset();
                        PetModels.reload(manager);
                    }
                });
    }

    public static MinecraftClient mc() {
        return MinecraftClient.getInstance();
    }
}
