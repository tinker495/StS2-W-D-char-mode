using BaseLib.Extensions;
using BaseLib.Utils.NodeFactories;
using Godot;
using MegaCrit.Sts2.Core.Nodes.Vfx;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

// A separate factory key keeps every other character's NCardTrailVfx conversion intact.
public sealed partial class ErenilBloodTrail : NCardTrailVfx
{
    internal const string ScenePath = "res://Sts2WD/scenes/erenil/blood_trail.tscn";

    internal static void Initialize()
    {
        _ = new Factory();
        ScenePath.RegisterSceneForConversion<ErenilBloodTrail>();
    }

    // With no named descendants BaseLib keeps the packed root as the direct
    // Sprites child that the native trail moves, fades and releases.
    private sealed class Factory() : NodeFactory<ErenilBloodTrail>([])
    {
        protected override void GenerateNode(Node target, INodeInfo required) { }
    }
}
