package com.pixy.werewolf.client.render;

import com.pixy.werewolf.PixyWerewolf;
import com.pixy.werewolf.entity.WerewolfBodyEntity;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.render.entity.MobEntityRenderer;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.MathHelper;

/** Renders the Werewolf body that replaces a transformed player's appearance. */
public class WerewolfBodyRenderer extends MobEntityRenderer<WerewolfBodyEntity, WerewolfRenderState, WerewolfModel> {
    private static final Identifier TEXTURE = PixyWerewolf.id("textures/entity/pixy_werewolf.png");

    public WerewolfBodyRenderer(EntityRendererFactory.Context ctx) {
        super(ctx, new WerewolfModel(ctx.getPart(WerewolfModel.LAYER)), 1.0f);
    }

    @Override
    public WerewolfRenderState createRenderState() { return new WerewolfRenderState(); }

    @Override
    public void updateRenderState(WerewolfBodyEntity entity, WerewolfRenderState state, float tickProgress) {
        super.updateRenderState(entity, state, tickProgress);
        state.attack = entity.getHandSwingProgress(tickProgress);
        state.inAir = !entity.isOnGround();
        state.vy = (float) entity.getVerticalSpeed();

        // transformation animation: the beast grows out of a small crouching shape
        int anim = entity.getAnimTicks();
        state.transform = anim <= 0 ? 1f : MathHelper.clamp(state.age / anim, 0f, 1f);
        float inv = 1f - state.transform;
        state.baseScale *= 0.5f + 0.5f * (1f - inv * inv);       // body expands to full alpha size
        // alpha roar for ~1.7s right after the transformation finishes
        state.roar = (anim > 0 && state.age >= anim && state.age < anim + 35f)
                ? (float) Math.sin((state.age - anim) / 35f * Math.PI) : 0f;

        // hide the body from its own owner in first person (the camera sits inside the head)
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc.player != null && entity.getOwnerEntityId() == mc.player.getId()
                && mc.options.getPerspective().isFirstPerson()) {
            state.invisible = true;
            state.invisibleToPlayer = true;
        }
    }

    @Override
    public Identifier getTexture(WerewolfRenderState state) { return TEXTURE; }
}
