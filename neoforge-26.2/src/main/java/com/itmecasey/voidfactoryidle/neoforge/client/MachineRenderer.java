package com.itmecasey.voidfactoryidle.neoforge.client;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.itmecasey.voidfactoryidle.VoidFactory;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import java.io.InputStreamReader;
import java.io.Reader;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.block.MovingBlockRenderState;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.renderer.blockentity.state.BlockEntityRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Draws the moving parts of the game's machines. A machine's body is a normal block model (built in Blockbench); each moving part is its own
 * model on a hidden "part" block, and this renderer draws those blocks on top of the machine, turned, slid or swung every frame. It runs
 * on every ModJS block entity but only does anything for a machine listed in {@code machine_parts.json}.
 *
 * <p>A machine is "working" while its synced {@code progress} value is above zero. Parts ease up to their working speed and back down to
 * their idle speed, so a spinning drum winds up and winds down instead of jumping.
 */
public final class MachineRenderer implements BlockEntityRenderer<BlockEntity, MachineRenderer.State> {
    private static final Identifier SPECS = Identifier.fromNamespaceAndPath(VoidFactory.MODID, "machine_parts.json");
    private static volatile Map<String, List<Spec>> specs;

    /** How one part moves: a spin around an axis, a slide along it, or a swing back and forth around it. */
    record Spec(Block part, String mode, int axis, float speed, float idleSpeed, float amplitude, float phase, float px, float py, float pz, float from, float to) {}

    /** What the renderer remembers about one machine between frames: its parts' phases and how far up to speed it is. */
    private static final class Motion {
        double lastTime = Double.NaN;
        float run;
        float[] phases = new float[0];
    }

    public static final class State extends BlockEntityRenderState {
        final List<MovingBlockRenderState> blocks = new ArrayList<>();
        List<Spec> parts = List.of();
        float[] phases = new float[0];
        float facingDegrees;
        double time;
    }

    private static final Map<Long, Motion> MOTION = new HashMap<>();
    private static final Map<Class<?>, Method> VALUE_METHODS = new HashMap<>();

    @Override
    public State createRenderState() {
        return new State();
    }

    private static Map<String, List<Spec>> specs() {
        Map<String, List<Spec>> loaded = specs;
        if (loaded != null) {
            return loaded;
        }
        Map<String, List<Spec>> map = new HashMap<>();
        try (Reader reader = new InputStreamReader(Minecraft.getInstance().getResourceManager().getResourceOrThrow(SPECS).open())) {
            JsonObject root = new Gson().fromJson(reader, JsonObject.class);
            for (Map.Entry<String, JsonElement> machine : root.entrySet()) {
                List<Spec> list = new ArrayList<>();
                JsonArray array = machine.getValue().getAsJsonArray();
                for (JsonElement element : array) {
                    JsonObject o = element.getAsJsonObject();
                    Block part = BuiltInRegistries.BLOCK.getValue(Identifier.parse(o.get("part").getAsString()));
                    String axis = o.has("axis") ? o.get("axis").getAsString() : "y";
                    // "count" copies of a part, "step" apart (pixels along a run, degrees around an arc): the slats of a belt
                    int count = o.has("count") ? o.get("count").getAsInt() : 1;
                    float step = o.has("step") ? o.get("step").getAsFloat() : 0F;
                    for (int k = 0; k < count; k++) {
                        list.add(new Spec(part, o.has("mode") ? o.get("mode").getAsString() : "spin", "x".equals(axis) ? 0 : "z".equals(axis) ? 2 : 1,
                                o.has("speed") ? o.get("speed").getAsFloat() : 20F, o.has("idle") ? o.get("idle").getAsFloat() : 0F,
                                o.has("amplitude") ? o.get("amplitude").getAsFloat() : 0F, (o.has("phase") ? o.get("phase").getAsFloat() : 0F) + k * step,
                                pivot(o, 0), pivot(o, 1), pivot(o, 2), o.has("from") ? o.get("from").getAsFloat() : 0F, o.has("to") ? o.get("to").getAsFloat() : 16F));
                    }
                }
                map.put(machine.getKey(), list);
            }
        } catch (Exception e) {
            VoidFactory.LOGGER.warn("machine_parts.json could not be read, machines keep still: {}", e.toString());
        }
        specs = map;
        return map;
    }

    /** One coordinate of a part's pivot in sixteenths of a block (the middle of the block when the file gives none). */
    private static float pivot(JsonObject o, int index) {
        return (o.has("pivot") ? o.getAsJsonArray("pivot").get(index).getAsFloat() : 8F) / 16F;
    }

    /** The synced {@code progress} value of a ModJS block entity, or -1 when it has none (read by name, ModJS is not a compile dependency). */
    private static int progress(BlockEntity entity) {
        try {
            Method method = VALUE_METHODS.computeIfAbsent(entity.getClass(), c -> {
                try {
                    return c.getMethod("getValue", String.class);
                } catch (NoSuchMethodException e) {
                    return null;
                }
            });
            return method == null ? -1 : (Integer) method.invoke(entity, "progress");
        } catch (ReflectiveOperationException | RuntimeException e) {
            return -1;
        }
    }

    @Override
    public void extractRenderState(BlockEntity entity, State state, float partialTicks, Vec3 cameraPosition, ModelFeatureRenderer.@org.jspecify.annotations.Nullable CrumblingOverlay breakProgress) {
        BlockEntityRenderer.super.extractRenderState(entity, state, partialTicks, cameraPosition, breakProgress);
        state.blocks.clear();
        state.parts = List.of();
        BlockState blockState = entity.getBlockState();
        Identifier id = BuiltInRegistries.BLOCK.getKey(blockState.getBlock());
        List<Spec> parts = id == null ? null : specs().get(id.getPath());
        if (parts == null || !(entity.getLevel() instanceof ClientLevel level)) {
            return;
        }
        Direction facing = blockState.hasProperty(BlockStateProperties.HORIZONTAL_FACING) ? blockState.getValue(BlockStateProperties.HORIZONTAL_FACING) : Direction.NORTH;
        state.facingDegrees = (facing.toYRot() + 180F) % 360F;   // the turn the block state gives a model built facing north

        double time = level.getGameTime() + partialTicks;
        state.time = time;
        Motion motion = MOTION.computeIfAbsent(entity.getBlockPos().asLong(), k -> new Motion());
        if (motion.phases.length != parts.size()) {
            motion.phases = new float[parts.size()];
            for (int i = 0; i < parts.size(); i++) {
                motion.phases[i] = parts.get(i).phase();
            }
        }
        double dt = Double.isNaN(motion.lastTime) ? 0 : Math.max(0, Math.min(5, time - motion.lastTime));
        motion.lastTime = time;
        boolean working = progress(entity) > 0;
        motion.run += ((working ? 1F : 0F) - motion.run) * (float) Math.min(1.0, dt * 0.08);
        for (int i = 0; i < parts.size(); i++) {
            Spec spec = parts.get(i);
            motion.phases[i] += (float) dt * (spec.idleSpeed() + (spec.speed() - spec.idleSpeed()) * motion.run);
        }
        state.parts = parts;
        state.phases = motion.phases.clone();
        BlockPos pos = entity.getBlockPos();
        for (Spec spec : parts) {
            MovingBlockRenderState moving = new MovingBlockRenderState();
            moving.randomSeedPos = pos;
            moving.blockPos = pos;
            moving.blockState = spec.part().defaultBlockState();
            moving.biome = level.getBiome(pos);
            moving.cardinalLighting = level.cardinalLighting();
            moving.lightEngine = level.getLightEngine();
            state.blocks.add(moving);
        }
    }

    @Override
    public void submit(State state, PoseStack poseStack, SubmitNodeCollector collector, CameraRenderState camera) {
        for (int i = 0; i < state.blocks.size(); i++) {
            Spec spec = state.parts.get(i);
            float phase = state.phases[i];
            poseStack.pushPose();
            poseStack.translate(0.5, 0.5, 0.5);
            poseStack.mulPose(Axis.YP.rotationDegrees(-state.facingDegrees));
            poseStack.translate(-0.5, -0.5, -0.5);
            if ("run".equals(spec.mode()) || "arc".equals(spec.mode())) {
                // belt slats: positions come from the world clock, so belts side by side stay in step and never depend on what the renderer remembered
                if ("run".equals(spec.mode())) {
                    float length = spec.to() - spec.from();
                    double along = spec.from() + Math.floorMod((long) Math.floor((spec.phase() + spec.speed() * state.time) * 1024.0), (long) (length * 1024.0)) / 1024.0;
                    double offset = (along - 8.0) / 16.0;
                    if (spec.axis() == 0) {
                        poseStack.translate(offset, 0, 0);
                        poseStack.translate(0.5, 0, 0.5);
                        poseStack.mulPose(Axis.YP.rotationDegrees(90F));
                        poseStack.translate(-0.5, 0, -0.5);
                    } else {
                        poseStack.translate(0, 0, offset);
                    }
                } else {
                    double range = spec.amplitude();
                    double moved = Math.floorMod((long) Math.floor((spec.phase() + Math.abs(spec.speed()) * state.time) * 1024.0), (long) (range * 1024.0)) / 1024.0;
                    double angle = spec.from() + (spec.speed() >= 0 ? moved : -moved);
                    poseStack.translate(spec.px(), spec.py(), spec.pz());
                    poseStack.mulPose(Axis.YP.rotationDegrees((float) angle));
                    poseStack.translate(-spec.px(), -spec.py(), -spec.pz());
                }
                collector.submitMovingBlock(poseStack, state.blocks.get(i), 0);
                poseStack.popPose();
                continue;
            }
            poseStack.translate(spec.px(), spec.py(), spec.pz());   // the motion happens around the part's own pivot
            Axis axis = spec.axis() == 0 ? Axis.XP : spec.axis() == 2 ? Axis.ZP : Axis.YP;
            switch (spec.mode()) {
                case "slide" -> {
                    double offset = spec.amplitude() * Math.sin(Math.toRadians(phase));
                    poseStack.translate(spec.axis() == 0 ? offset : 0, spec.axis() == 1 ? offset : 0, spec.axis() == 2 ? offset : 0);
                }
                case "swing" -> poseStack.mulPose(axis.rotationDegrees((float) (spec.amplitude() * Math.sin(Math.toRadians(phase)))));
                default -> poseStack.mulPose(axis.rotationDegrees(phase));
            }
            poseStack.translate(-spec.px(), -spec.py(), -spec.pz());
            collector.submitMovingBlock(poseStack, state.blocks.get(i), 0);
            poseStack.popPose();
        }
    }

    @Override
    public AABB getRenderBoundingBox(BlockEntity blockEntity) {
        return new AABB(blockEntity.getBlockPos()).inflate(0.5);
    }

    /** Forgets what was cached from the resources (called when resources reload, so an edited machine_parts.json is picked up). */
    public static void reload() {
        specs = null;
        MOTION.clear();
    }
}
