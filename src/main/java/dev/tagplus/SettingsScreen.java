package dev.tagplus;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.text.Text;

/** The "Press H" settings popup. */
public class SettingsScreen extends Screen {
    private ButtonWidget petButton, effectButton, hudButton, crackButton;

    public SettingsScreen() {
        super(Text.translatable("tagplus.screen.title"));
    }

    @Override
    protected void init() {
        int w = 200, x = width / 2 - w / 2, y = height / 2 - 62;
        TagPlusConfig c = TagPlusConfig.get();
        petButton = addDrawableChild(ButtonWidget.builder(Text.empty(), b -> {
            c.pet = c.pet + 1 >= PetModels.ORDER.size() ? -1 : c.pet + 1;
            refresh();
        }).dimensions(x, y, w, 20).build());
        effectButton = addDrawableChild(ButtonWidget.builder(Text.empty(), b -> {
            c.effect = c.effect + 1 >= TagPlusConfig.EFFECTS.length ? -1 : c.effect + 1;
            refresh();
        }).dimensions(x, y + 24, w, 20).build());
        hudButton = addDrawableChild(ButtonWidget.builder(Text.empty(), b -> {
            c.hud = !c.hud;
            refresh();
        }).dimensions(x, y + 48, w, 20).build());
        crackButton = addDrawableChild(ButtonWidget.builder(Text.empty(), b -> {
            c.cracks = !c.cracks;
            refresh();
        }).dimensions(x, y + 72, w, 20).build());
        addDrawableChild(ButtonWidget.builder(Text.translatable("tagplus.done"), b -> close())
                .dimensions(x, y + 100, w, 20).build());
        refresh();
    }

    private static Text onOff(boolean v) {
        return Text.translatable(v ? "tagplus.on" : "tagplus.off");
    }

    private void refresh() {
        TagPlusConfig c = TagPlusConfig.get();
        Text pet = c.pet < 0 ? Text.translatable("tagplus.none") : Text.translatable("tagplus.pet." + PetModels.ORDER.get(c.pet));
        Text fx = c.effect < 0 ? Text.translatable("tagplus.none") : Text.translatable("tagplus.effect." + TagPlusConfig.EFFECTS[c.effect]);
        petButton.setMessage(Text.translatable("tagplus.option.pet", pet));
        effectButton.setMessage(Text.translatable("tagplus.option.effect", fx));
        hudButton.setMessage(Text.translatable("tagplus.option.hud", onOff(c.hud)));
        crackButton.setMessage(Text.translatable("tagplus.option.cracks", onOff(c.cracks)));
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        super.render(context, mouseX, mouseY, delta);
        context.drawCenteredTextWithShadow(textRenderer, title, width / 2, height / 2 - 82, 0xFFFFFF);
    }

    @Override
    public void close() {
        TagPlusConfig.save();
        super.close();
    }
}
