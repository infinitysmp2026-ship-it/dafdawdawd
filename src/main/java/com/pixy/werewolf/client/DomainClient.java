package com.pixy.werewolf.client;

import com.pixy.werewolf.network.ModNetworking;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.world.ClientWorld;
import net.minecraft.particle.DustParticleEffect;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;

/**
 * Client-side visuals of the Summoning Domain (anime "domain expansion" style). Nothing touches world blocks.
 *  - white/red screen flash on activation
 *  - expanding shockwave wall of light + smoke
 *  - spinning red/purple hexagram magic circle on the ground at the domain centre
 *  - radial speed lines, pulsing red vignette, dark-violet haze while inside
 *  - floating runes, embers and light streaks around you
 * Particle counts are small and only spawned near the camera, never across the whole 50-block radius.
 */
public final class DomainClient {
    private static final int EXPAND_TICKS = 15;
    private static final int FADE_OUT_TICKS = 20;
    private static final double CIRCLE_R = 9.0, INNER_R = 5.5;

    private static boolean active;
    private static ClientWorld world;
    private static Vec3d center = Vec3d.ZERO;
    private static int radius;
    private static long clientTicks;
    private static long startTick;
    private static long endTick;

    private DomainClient() {}

    public static void apply(ModNetworking.DomainS2C p) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (p.durationTicks() <= 0) { active = false; return; }
        active = true;
        world = mc.world;
        center = new Vec3d(p.x(), p.y(), p.z());
        radius = p.radius();
        startTick = clientTicks;
        endTick = clientTicks + p.durationTicks();
    }

    public static void clear() { active = false; world = null; }

    private static float currentRadius() {
        float t = MathHelper.clamp((clientTicks - startTick) / (float) EXPAND_TICKS, 0f, 1f);
        float eased = 1f - (1f - t) * (1f - t);
        return radius * eased;
    }

    private static float fade() {
        long left = endTick - clientTicks;
        return MathHelper.clamp(left / (float) FADE_OUT_TICKS, 0f, 1f);
    }

    private static double distToCenter(MinecraftClient mc) {
        return new Vec3d(mc.player.getX(), mc.player.getY(), mc.player.getZ()).distanceTo(center);
    }

    /** 0..1: how strongly the domain affects the local player right now. */
    private static float intensity(MinecraftClient mc) {
        if (!active || mc.player == null || mc.world != world) return 0f;
        float edge = MathHelper.clamp((currentRadius() - (float) distToCenter(mc)) / 6f, 0f, 1f);
        return edge * fade();
    }

    // =====================================================================
    // world particles
    // =====================================================================
    public static void tick(MinecraftClient client) {
        clientTicks++;
        if (!active) return;
        if (client.world != world || clientTicks >= endTick) { if (client.world != world || clientTicks > endTick) active = false; return; }
        if (client.player == null) return;
        var rnd = client.player.getRandom();
        var pm = client.particleManager;
        long age = clientTicks - startTick;
        double px = client.player.getX(), py = client.player.getY(), pz = client.player.getZ();

        // 1) expanding wall: light + smoke + red dust, only the part near the camera
        if (age <= EXPAND_TICKS) {
            float r = currentRadius();
            for (int i = 0; i < 36; i++) {
                double a = rnd.nextDouble() * Math.PI * 2;
                double x = center.x + Math.cos(a) * r, z = center.z + Math.sin(a) * r;
                if (client.player.squaredDistanceTo(x, py, z) > 56 * 56) continue;
                double y = py + rnd.nextDouble() * 5;
                pm.addParticle(ParticleTypes.END_ROD, x, y, z, 0, 0.05, 0);
                pm.addParticle(ParticleTypes.LARGE_SMOKE, x, y, z, 0, 0.02, 0);
                if (i % 3 == 0) pm.addParticle(new DustParticleEffect(0xFF2030, 1.4f), x, y, z, 0, 0.03, 0);
            }
        }

        // 2) spinning hexagram magic circle at the centre (visible from up to 70 blocks)
        if (distToCenter(client) < 70) {
            double spin = clientTicks * 0.04;
            for (int i = 0; i < 26; i++) {
                int shape = rnd.nextInt(4);
                double x, z;
                int color = rnd.nextBoolean() ? 0xFF2030 : 0xB030FF;
                if (shape == 0) {                       // outer circle
                    double a = rnd.nextDouble() * Math.PI * 2;
                    x = center.x + Math.cos(a) * CIRCLE_R; z = center.z + Math.sin(a) * CIRCLE_R;
                } else if (shape == 1) {                // inner circle, counter-rotating feel
                    double a = rnd.nextDouble() * Math.PI * 2;
                    x = center.x + Math.cos(a) * INNER_R; z = center.z + Math.sin(a) * INNER_R;
                } else {                                // hexagram: two triangles
                    int tri = rnd.nextInt(2), edge = rnd.nextInt(3);
                    double a1 = spin + tri * Math.PI / 3 + edge * Math.PI * 2 / 3;
                    double a2 = a1 + Math.PI * 2 / 3;
                    double f = rnd.nextDouble();
                    x = center.x + (Math.cos(a1) * (1 - f) + Math.cos(a2) * f) * CIRCLE_R;
                    z = center.z + (Math.sin(a1) * (1 - f) + Math.sin(a2) * f) * CIRCLE_R;
                }
                pm.addParticle(new DustParticleEffect(color, 1.1f), x, center.y + 0.08, z, 0, 0, 0);
                if (i % 8 == 0) pm.addParticle(ParticleTypes.END_ROD, x, center.y + 0.1, z, 0, 0.1, 0);
            }
        }

        // 3) atmosphere around the player once inside
        if (intensity(client) > 0.05f) {
            for (int i = 0; i < 3; i++) {
                pm.addParticle(ParticleTypes.ENCHANT, px + (rnd.nextDouble() - 0.5) * 8, py + 0.5 + rnd.nextDouble() * 3, pz + (rnd.nextDouble() - 0.5) * 8,
                        0, 0.4, 0);
            }
            for (int i = 0; i < 3; i++) {
                pm.addParticle(ParticleTypes.SMOKE, px + (rnd.nextDouble() - 0.5) * 28, py + rnd.nextDouble() * 6, pz + (rnd.nextDouble() - 0.5) * 28,
                        (rnd.nextDouble() - 0.5) * 0.02, 0.01, (rnd.nextDouble() - 0.5) * 0.02);
            }
            if (clientTicks % 2 == 0) {
                pm.addParticle(ParticleTypes.LARGE_SMOKE, px + (rnd.nextDouble() - 0.5) * 24, py + rnd.nextDouble() * 3, pz + (rnd.nextDouble() - 0.5) * 24, 0, 0.01, 0);
                pm.addParticle(new DustParticleEffect(0xFF2030, 0.9f), px + (rnd.nextDouble() - 0.5) * 18, py + rnd.nextDouble() * 3, pz + (rnd.nextDouble() - 0.5) * 18, 0, 0.05, 0); // embers
            }
            if (clientTicks % 4 == 0) {
                pm.addParticle(ParticleTypes.END_ROD, px + (rnd.nextDouble() - 0.5) * 20, py + rnd.nextDouble() * 2, pz + (rnd.nextDouble() - 0.5) * 20, 0, 0.18, 0); // light streaks
                pm.addParticle(ParticleTypes.REVERSE_PORTAL, px + (rnd.nextDouble() - 0.5) * 10, py + rnd.nextDouble() * 3, pz + (rnd.nextDouble() - 0.5) * 10, 0, 0.1, 0);
            }
        }
    }

    // =====================================================================
    // screen overlay
    // =====================================================================
    public static void renderOverlay(DrawContext ctx) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (!active || mc.player == null || mc.world != world) return;
        int w = ctx.getScaledWindowWidth(), h = ctx.getScaledWindowHeight();
        long age = clientTicks - startTick;

        // activation flash: white -> red
        if (age < 12) {
            float f = 1f - age / 12f;
            ctx.fill(0, 0, w, h, argb(0.85f * f, 255, 255, 255));
            ctx.fill(0, 0, w, h, argb(0.35f * f, 255, 20, 30));
        }

        float k = intensity(mc);
        if (k <= 0.01f) return;
        float pulse = 0.6f + 0.4f * (float) Math.sin(clientTicks * 0.15);

        ctx.fill(0, 0, w, h, argb(0.40f * k, 16, 0, 22));                       // dark-violet haze
        ctx.fillGradient(0, 0, w, h / 4, argb(0.55f * k * pulse, 170, 0, 25), 0); // red energy top
        ctx.fillGradient(0, h * 3 / 4, w, h, 0, argb(0.60f * k * pulse, 120, 0, 40)); // violet energy bottom
        int steps = 10, bw = Math.max(2, w / 36);
        for (int i = 0; i < steps; i++) {                                         // red vignette on the sides
            float a = 0.45f * k * pulse * (1f - i / (float) steps);
            ctx.fill(i * bw, 0, (i + 1) * bw, h, argb(a, 160, 0, 25));
            ctx.fill(w - (i + 1) * bw, 0, w - i * bw, h, argb(a, 160, 0, 25));
        }

        // radial speed lines streaming outwards (strong at the start, lighter afterwards)
        float lineAlpha = (age < 40 ? 0.75f : 0.30f) * k;
        int rays = age < 40 ? 26 : 14;
        float cx = w / 2f, cy = h / 2f, maxR = (float) Math.hypot(cx, cy);
        float phase = (clientTicks * 0.045f) % 1f;
        for (int i = 0; i < rays; i++) {
            double ang = i * Math.PI * 2 / rays + ((i * 7919) % 100) / 100.0 * 0.12;
            for (int sIdx = 0; sIdx < 9; sIdx++) {
                float t = ((sIdx / 9f) + phase + (i % 3) * 0.11f) % 1f;
                float r = maxR * (0.30f + 0.70f * t);
                int size = 1 + (int) (4 * t);
                int x = (int) (cx + Math.cos(ang) * r), y = (int) (cy + Math.sin(ang) * r);
                ctx.fill(x, y, x + size, y + size, argb(lineAlpha * t, 255, 235, 235));
            }
        }
    }

    private static int argb(float a, int r, int g, int b) {
        int ai = MathHelper.clamp((int) (a * 255f), 0, 255);
        return (ai << 24) | (r << 16) | (g << 8) | b;
    }
}
