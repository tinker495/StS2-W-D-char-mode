using BaseLib.Abstracts;
using BaseLib.Extensions;
using Godot;
using HarmonyLib;
using MegaCrit.Sts2.Core.Bindings.MegaSpine;
using MegaCrit.Sts2.Core.Helpers;
using MegaCrit.Sts2.Core.Nodes.Screens.Shops;

namespace Sts2WD.Sts2WDCode.Characters;

/// <summary>
/// NMerchantCharacter binds its first child as the player. BaseLib's scene
/// wrapper must be out of the way before the merchant enters the tree.
/// </summary>
[HarmonyPatch(typeof(CustomCharacterModel), nameof(CustomCharacterModel.RegisterSceneConversions))]
internal static class SpineMerchantScenePatch
{
    private static void Postfix(CustomCharacterModel __instance)
    {
        if (__instance.GetType().Assembly != typeof(MainFile).Assembly)
            return;

        // BaseLib 3.4.8 stores the callback with `as Action<Node>`. A method group
        // inferred as Action<NMerchantCharacter> would be silently dropped.
        Action<Node> promote = PromoteSpineMerchantChild;
        __instance.CustomMerchantAnimPath?.RegisterSceneForConversion<NMerchantCharacter>(promote);
    }

    internal static void PromoteSpineMerchantChild(Node node)
    {
        if (node is not NMerchantCharacter merchant || merchant.GetChildCount() == 0)
            return;

        var wrapper = merchant.GetChild(0);
        var spine = wrapper.GetNodeOrNull("%Visuals");
        if (spine == null || spine.GetClass() != MegaSprite.spineClassName)
            return;

        spine.UniqueNameInOwner = false;
        spine.Owner = null;
        wrapper.RemoveChild(spine);
        merchant.RemoveChild(wrapper);
        merchant.AddChild(spine);
        spine.Owner = merchant;
        foreach (var sub in spine.GetChildren())
            sub.Owner = merchant;
        wrapper.QueueFree();

        // The merchant seeks to a random time in _Ready. A late addition can
        // reach its first draw before Spine gets a tick, showing only a shadow.
        merchant.Connect(Node.SignalName.Ready, Callable.From(() =>
            merchant.RunWhenSpineReady(new MegaSprite(spine), _ => spine.Call("update_skeleton", 0f))),
            (uint)GodotObject.ConnectFlags.OneShot);
    }
}
