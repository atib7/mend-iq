package dev.mendinginfo;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.util.ScreenshotRecorder;
import org.spongepowered.asm.mixin.MixinEnvironment;

/** Added to the mod only while testing on CI; never part of a released jar. */
public final class SmokeTest implements ClientModInitializer {
    private int ticks;

    @Override
    public void onInitializeClient() {
        ClientTickEvents.END_CLIENT_TICK.register(client -> {
            if (client.getOverlay() != null || client.currentScreen == null) return;
            ticks++;
            if (ticks == 20) {
                // Loads every mixin target, so a hook that no longer matches fails here.
                MixinEnvironment.getCurrentEnvironment().audit();
                Screen parent = client.currentScreen;
                client.setScreen(new MendingSettingsScreen(parent));
                System.out.println("SMOKE: settings screen opened");
            } else if (ticks == 300) {
                ScreenshotRecorder.saveScreenshot(client.runDirectory, client.getFramebuffer(), message -> {});
            } else if (ticks == 400) {
                if (!(client.currentScreen instanceof MendingSettingsScreen)) throw new IllegalStateException("SMOKE: screen lost");
                System.out.println("SMOKE: passed");
                client.scheduleStop();
            }
        });
    }
}
