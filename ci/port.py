"""Rewrite the 1.21.11 sources in place so they build for an older 1.21.x release.

Run on a throwaway checkout only. Every rule fails loudly if its text has gone missing.
Usage: python3 ci/port.py 1.21.4
"""
import pathlib
import re
import sys

mc = sys.argv[1]
patch = int((mc.split(".") + ["0"])[2])
JAVA = pathlib.Path("src/main/java/dev/mendinginfo")


def swap(name, old, new, count=1):
    """Replace exactly `count` occurrences of `old`."""
    file = JAVA / name
    text = file.read_text(encoding="utf-8")
    found = text.count(old)
    if found != count:
        raise SystemExit(f"{mc} {name}: expected {count} of {old!r}, found {found}")
    file.write_text(text.replace(old, new), encoding="utf-8")


HUD = "MendingHud.java"
BOTTLE = "HudBottleSprite.java"
PREVIEW = "MendingPreview.java"
SETTINGS = "MendingSettingsScreen.java"
MOVE = "HudPositionScreen.java"
CLIENT = "MendingInfoClient.java"
KEYS = "mixin/KeyboardMixin.java"

if patch < 11:
    swap("mixin/HandledScreenMixin.java", "Slot slot, int mouseX, int mouseY, CallbackInfo ci", "Slot slot, CallbackInfo ci")
    swap(BOTTLE, "ITEMS_ATLAS_TEXTURE", "BLOCK_ATLAS_TEXTURE")
    swap(SETTINGS, "value.toString()),\n                        Math.clamp(setting, PixelScale.AUTO, max))", "value.toString()))")
    swap(SETTINGS, ".values(options).tooltip(",
         ".values(options).initially(Math.clamp(setting, PixelScale.AUTO, max)).tooltip(")

if patch < 9:
    # Input events were plain numbers before 1.21.9.
    swap(BOTTLE, "client.getAtlasManager().getSprite(BOTTLE)",
         "client.getSpriteAtlas(BOTTLE.getAtlasId()).apply(BOTTLE.getTextureId())")
    swap(CLIENT, "import net.minecraft.client.input.KeyInput;\n", "")
    swap(CLIENT, "onKeyPress(KeyInput input)", "onKeyPress(int key, int scancode)")
    swap(CLIENT, "InputUtil.fromKeyCode(input)", "InputUtil.fromKeyCode(key, scancode)")

    swap(KEYS, "import net.minecraft.client.input.KeyInput;\n", "")
    swap(KEYS, "long window, int action, KeyInput input,", "long window, int key, int scancode, int action, int modifiers,")
    swap(KEYS, "onKeyPress(input)", "onKeyPress(key, scancode)")

    for screen in (SETTINGS, MOVE):
        swap(screen, "import net.minecraft.client.gui.Click;\n", "")
        swap(screen, "import net.minecraft.client.input.KeyInput;\n", "")

    swap(SETTINGS, "keyPressed(KeyInput input)", "keyPressed(int keyCode, int scanCode, int modifiers)")
    swap(SETTINGS, "super.keyPressed(input)", "super.keyPressed(keyCode, scanCode, modifiers)")
    swap(SETTINGS, "input.key() ==", "keyCode ==")
    swap(SETTINGS, "InputUtil.fromKeyCode(input)", "InputUtil.fromKeyCode(keyCode, scanCode)")
    swap(SETTINGS, "mouseClicked(Click click, boolean doubled) {", "mouseClicked(double mouseX, double mouseY, int button) {")
    swap(SETTINGS, "super.mouseClicked(click, doubled)", "super.mouseClicked(mouseX, mouseY, button)")

    swap(MOVE, "mouseClicked(Click click, boolean doubled) {", "mouseClicked(double mouseX, double mouseY, int button) {")
    swap(MOVE, "super.mouseClicked(click, doubled)", "super.mouseClicked(mouseX, mouseY, button)")
    swap(MOVE, "mouseDragged(Click click, double dx, double dy)", "mouseDragged(double mouseX, double mouseY, int button, double dx, double dy)")
    swap(MOVE, "super.mouseDragged(click, dx, dy)", "super.mouseDragged(mouseX, mouseY, button, dx, dy)")
    swap(MOVE, "mouseReleased(Click click)", "mouseReleased(double mouseX, double mouseY, int button)")
    swap(MOVE, "super.mouseReleased(click)", "super.mouseReleased(mouseX, mouseY, button)")
    swap(MOVE, "click.button()", "button", 3)
    swap(MOVE, "click.x()", "mouseX", 4)
    swap(MOVE, "click.y()", "mouseY", 4)
    swap(MOVE, "keyPressed(KeyInput key)", "keyPressed(int keyCode, int scanCode, int modifiers)")
    swap(MOVE, "switch (key.key())", "switch (keyCode)")
    swap(MOVE, "super.keyPressed(key)", "super.keyPressed(keyCode, scanCode, modifiers)")

if patch < 6:
    # GUI drawing used a 3D matrix stack and render layers before 1.21.6.
    for file in JAVA.glob("*.java"):
        text = file.read_text(encoding="utf-8")
        text = text.replace("matrices.pushMatrix()", "matrices.push()").replace("matrices.popMatrix()", "matrices.pop()")
        text = text.replace("client.getWindow().getScaleFactor()", "(int) client.getWindow().getScaleFactor()")
        text = text.replace("MinecraftClient.getInstance().getWindow().getScaleFactor()",
                            "(int) MinecraftClient.getInstance().getWindow().getScaleFactor()")
        text = text.replace("import net.minecraft.client.gl.RenderPipelines;\n",
                            "import net.minecraft.client.render.RenderLayer;\n")
        text = text.replace("RenderPipelines.GUI_TEXTURED", "RenderLayer::getGuiTextured")
        file.write_text(text, encoding="utf-8")

    swap(HUD, "matrices.translate(left, top).scale(scale);",
         "matrices.translate(left, top, 0);\n            matrices.scale(scale, scale, 1);")
    swap(HUD, "matrices.translate(iconLeft, bottom - 2 - size - raise).scale(bottlePixels / (float) parentPixels);",
         "matrices.translate(iconLeft, bottom - 2 - size - raise, 0);\n"
         "            matrices.scale(bottlePixels / (float) parentPixels, bottlePixels / (float) parentPixels, 1);")
    swap("PixelNumbers.java",
         "matrices.translate(left / (float) parentPixels, top / (float) parentPixels)\n"
         "                    .scale(textPixels / (float) parentPixels);",
         "matrices.translate(left / (float) parentPixels, top / (float) parentPixels, 0);\n"
         "            matrices.scale(textPixels / (float) parentPixels, textPixels / (float) parentPixels, 1);")
    swap(BOTTLE, "PixelScale.pixelsPerUnit(matrices, guiPixels)",
         "PixelScale.pixelsPerUnit(matrices.peek().getPositionMatrix(), guiPixels)")
    swap(BOTTLE, "layout.width() * density / (2 * screenPixels), bottom);",
         "layout.width() * density / (2 * screenPixels), bottom, 0);")
    swap(BOTTLE, "matrices.translate(layout.iconX(), layout.iconY());", "matrices.translate(layout.iconX(), layout.iconY(), 0);")
    # Items are drawn with depth, so lift the count above the bottle or it would be hidden.
    swap(BOTTLE, "            if (layout.compact()) {\n                PixelNumbers",
         "            matrices.translate(0, 0, 200);\n            if (layout.compact()) {\n                PixelNumbers")

    scale = "PixelScale.java"
    swap(scale, "import org.joml.Matrix3x2f;", "import net.minecraft.client.util.math.MatrixStack;\nimport org.joml.Matrix4f;")
    swap(scale, "pixelsPerUnit(Matrix3x2f pose", "pixelsPerUnit(Matrix4f pose")
    swap(scale, "alignToScreen(Matrix3x2f pose, int guiPixels, int density) {",
         "alignToScreen(MatrixStack matrices, int guiPixels, int density) {\n"
         "        Matrix4f pose = matrices.peek().getPositionMatrix();")
    swap(scale, "pose.scale(units / width, units / height);", "matrices.scale(units / width, units / height, 1);")
    swap(scale, "pose.setTranslation(Math.round(pose.m20() * guiPixels) / (float) guiPixels,\n"
                "                Math.round(pose.m21() * guiPixels) / (float) guiPixels);",
         "pose = matrices.peek().getPositionMatrix();\n"
         "        pose.m30(Math.round(pose.m30() * guiPixels) / (float) guiPixels);\n"
         "        pose.m31(Math.round(pose.m31() * guiPixels) / (float) guiPixels);")

    # The HUD element registry is newer; hook the classic HUD callback instead.
    swap(CLIENT, "import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;\n"
                 "import net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements;\n",
         "import net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback;\n")
    swap(CLIENT, "HudElementRegistry.attachElementAfter(VanillaHudElements.HOTBAR, Identifier.of(ID, \"armor\"),\n"
                 "                (context, tickCounter) -> MendingHud.render(context, config));",
         "HudRenderCallback.EVENT.register((context, tickCounter) -> {\n"
         "            if (!MinecraftClient.getInstance().options.hudHidden) MendingHud.render(context, config);\n"
         "        });")
    swap(CLIENT, "import net.minecraft.util.Identifier;\n", "")

if patch < 5:
    swap("MendingLoadout.java", "inventory.getMainStacks()", "inventory.main")
    swap("MendingPlan.java", "inventory.getMainStacks()", "inventory.main")
    # Item models changed in 1.21.5; older releases use the vanilla bottle sprite directly.
    swap(BOTTLE, "refresh(client, stack);", "refresh(client);")
    swap(BOTTLE, "private void refresh(MinecraftClient client, ItemStack stack) {", "private void refresh(MinecraftClient client) {")
    text = (JAVA / BOTTLE).read_text(encoding="utf-8")
    text, hits = re.subn(r"            var model = new ItemRenderState\(\);.*?sprite = usable\(particle\) \? particle : current;\n",
                         "            sprite = current;\n", text, flags=re.S)
    if hits != 1:
        raise SystemExit(f"{mc}: bottle model lookup not found")
    for unused in ("render.item.ItemRenderState", "item.ItemDisplayContext", "util.math.random.Random"):
        text = text.replace(f"import net.minecraft.client.{unused};\n", "").replace(f"import net.minecraft.{unused};\n", "")
    (JAVA / BOTTLE).write_text(text, encoding="utf-8")
    swap(BOTTLE, "new NativeImageBackedTexture(() -> id.toString(), resize(source, size))",
         "new NativeImageBackedTexture(resize(source, size))")

if patch < 2:
    swap(HUD, "context.drawStackOverlay(", "context.drawItemInSlot(")
    swap(PREVIEW, "context.drawStackOverlay(", "context.drawItemInSlot(")
    # Pixels are ABGR here; resize() treats the colour channels alike, so the order carries through.
    swap(BOTTLE, "getColorArgb(", "getColor(", 2)
    swap(BOTTLE, "setColorArgb(", "setColor(")
    swap(HUD, "        context.drawGuiTexture(RenderLayer::getGuiTextured, HOTBAR, HOTBAR_WIDTH, FRAME_HEIGHT,\n                0, 0,",
         "        com.mojang.blaze3d.systems.RenderSystem.enableBlend();\n"
         "        context.drawGuiTexture(HOTBAR, HOTBAR_WIDTH, FRAME_HEIGHT,\n                0, 0,")
    swap(HUD, "context.drawGuiTexture(RenderLayer::getGuiTextured, ", "context.drawGuiTexture(")
    swap(PREVIEW, "context.drawTexture(RenderLayer::getGuiTextured, ", "context.drawTexture(")
    swap(PREVIEW, "import net.minecraft.client.render.RenderLayer;\n", "")
    swap(BOTTLE, "context.drawSpriteStretched(RenderLayer::getGuiTextured, sprite, 0, 0, ITEM_SIZE, ITEM_SIZE);",
         "com.mojang.blaze3d.systems.RenderSystem.enableBlend();\n"
         "            context.drawSprite(0, 0, 0, ITEM_SIZE, ITEM_SIZE, sprite);")
    swap(BOTTLE, "context.drawTexture(RenderLayer::getGuiTextured, texture, 0, 0, 0, 0, ITEM_SIZE, ITEM_SIZE,\n"
                 "                physicalSize, physicalSize, physicalSize, physicalSize);",
         "com.mojang.blaze3d.systems.RenderSystem.enableBlend();\n"
         "        context.drawTexture(texture, 0, 0, ITEM_SIZE, ITEM_SIZE, 0, 0,\n"
         "                physicalSize, physicalSize, physicalSize, physicalSize);")
    swap(BOTTLE, "import net.minecraft.client.render.RenderLayer;\n", "")
