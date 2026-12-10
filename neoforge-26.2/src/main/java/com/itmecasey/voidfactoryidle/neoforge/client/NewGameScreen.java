package com.itmecasey.voidfactoryidle.neoforge.client;

import com.itmecasey.voidfactoryidle.VoidFactory;
import java.lang.reflect.Method;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.worldselection.CreateWorldScreen;
import net.minecraft.client.gui.screens.worldselection.WorldCreationUiState;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.world.Difficulty;

/**
 * The only thing a new game asks for is a name. The world is always a Void Factory world (our void platform world type), in survival, with
 * no cheats and no choices about the rest. Under the hood this drives the game's own world creation: it opens the vanilla Create World
 * screen out of sight, fills it in and presses Create, so everything the game normally does for a new world (folder, saves, data packs)
 * stays correct. {@link UiShell} keeps the vanilla screen from being shown, from this flow and from every other place that opens it.
 */
final class NewGameScreen extends Screen {
    private static final Identifier WORLD_TYPE = Identifier.fromNamespaceAndPath(VoidFactory.MODID, "void_factory");
    private static volatile String pendingName;
    private static volatile long lastBegin;

    private final Screen back;
    private EditBox name;

    NewGameScreen(Screen back) {
        super(Component.literal("New Game"));
        this.back = back;
    }

    @Override
    protected void init() {
        int x = this.width / 2 - 100;
        int y = this.height / 2 - 24;
        this.name = new EditBox(this.font, x, y, 200, 20, Component.literal("Name"));
        this.name.setMaxLength(32);
        this.name.setValue("Void Factory");
        this.name.setHint(Component.literal("Name your factory"));
        addRenderableWidget(this.name);
        setInitialFocus(this.name);
        addRenderableWidget(Button.builder(Component.literal("Create"), button -> create()).bounds(x, y + 30, 200, 20).build());
        addRenderableWidget(Button.builder(Component.literal("Back"), button -> onClose()).bounds(x, y + 54, 200, 20).build());
    }

    @Override
    public void extractRenderState(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float a) {
        super.extractRenderState(graphics, mouseX, mouseY, a);
        graphics.centeredText(this.font, this.title, this.width / 2, this.height / 2 - 52, 0xFFE8ECF2);
    }

    @Override
    public void onClose() {
        this.minecraft.gui.setScreen(this.back);
    }

    private void create() {
        begin(this.minecraft, this.back, this.name.getValue());
    }

    /** Starts the creation of a world with this name (a blank name becomes "Void Factory"). */
    static void begin(Minecraft mc, Screen back, String typed) {
        String text = typed == null ? "" : typed.strip();
        pendingName = text.isEmpty() ? "Void Factory" : text;
        lastBegin = System.currentTimeMillis();
        CreateWorldScreen.openFresh(mc, () -> mc.gui.setScreen(back));
    }

    /** True for a minute after a creation was started: the time to log what the game does with it. */
    static boolean recentlyCreating() {
        return System.currentTimeMillis() - lastBegin < 60_000L;
    }

    /** True while the vanilla Create World screen is being driven by this flow (it is invisible and closes itself). */
    static boolean creating() {
        return pendingName != null;
    }

    /**
     * Called when the vanilla Create World screen has been built: picks the Void Factory world type, the name, survival, no cheats, and
     * presses Create. Does nothing unless a name is pending.
     */
    static void drive(CreateWorldScreen screen) {
        String wanted = pendingName;
        if (wanted == null) {
            return;
        }
        pendingName = null;
        try {
            WorldCreationUiState state = screen.getUiState();
            boolean found = false;
            for (var list : java.util.List.of(state.getNormalPresetList(), state.getAltPresetList())) {
                for (WorldCreationUiState.WorldTypeEntry entry : list) {
                    if (entry.preset() != null && entry.preset().unwrapKey().map(k -> k.identifier().equals(WORLD_TYPE)).orElse(false)) {
                        state.setWorldType(entry);
                        found = true;
                    }
                }
            }
            if (!found) {
                VoidFactory.LOGGER.warn("The Void Factory world type was not found, the new world uses the default type");
            }
            state.setName(wanted);
            state.setGameMode(WorldCreationUiState.SelectedGameMode.SURVIVAL);
            state.setDifficulty(Difficulty.NORMAL);
            state.setAllowCommands(false);
            state.setGenerateStructures(false);
            state.setBonusChest(false);
            VoidFactory.LOGGER.info("New Game: world type found = {}, name = {}", found, wanted);
            Method create = CreateWorldScreen.class.getDeclaredMethod("onCreate");
            create.setAccessible(true);
            Minecraft.getInstance().execute(() -> {
                try {
                    create.invoke(screen);
                } catch (ReflectiveOperationException e) {
                    VoidFactory.LOGGER.error("Could not create the new world", e);
                }
            });
        } catch (ReflectiveOperationException | RuntimeException e) {
            VoidFactory.LOGGER.error("Could not set up the new world", e);
        }
    }
}
