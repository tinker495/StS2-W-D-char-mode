using BaseLib.Utils;
using Godot;
using HarmonyLib;
using MegaCrit.Sts2.Core.Entities.Players;
using MegaCrit.Sts2.Core.HoverTips;
using MegaCrit.Sts2.Core.Models;
using MegaCrit.Sts2.Core.Nodes.Combat;
using MegaCrit.Sts2.Core.Nodes.HoverTips;

namespace Sts2WD.Sts2WDCode.Characters.Erenil;

public partial class ErenilManaBorder : Control
{
    private static readonly AccessTools.FieldRef<NEnergyCounter, Player> CounterPlayer =
        AccessTools.FieldRefAccess<NEnergyCounter, Player>("_player");
    private static readonly AccessTools.FieldRef<NEnergyCounter, HoverTip> CounterHoverTip =
        AccessTools.FieldRefAccess<NEnergyCounter, HoverTip>("_hoverTip");
    private static readonly AddedNode<NEnergyCounter, ErenilManaBorder> Borders = new(counter => new ErenilManaBorder
    {
        Name = nameof(ErenilManaBorder),
        _counter = counter,
        _player = CounterPlayer(counter),
        _orb = counter.GetNode<TextureRect>("Layers/Layer1"),
        MouseFilter = MouseFilterEnum.Ignore,
        FocusMode = FocusModeEnum.None,
        ZIndex = 3
    });

    private Player _player = null!;
    private NEnergyCounter _counter = null!;
    private TextureRect _orb = null!;
    private bool _hovering;
    private bool _showingManaTip;

    public static void Initialize() => _ = Borders;

    public override void _EnterTree()
    {
        _player.Creature.PowerApplied += OnPowerChanged;
        _player.Creature.PowerRemoved += OnPowerChanged;
        _player.Creature.PowerIncreased += OnPowerIncreased;
        _player.Creature.PowerDecreased += OnPowerDecreased;
        _orb.Resized += QueueRedraw;
        _counter.MouseEntered += OnHovered;
        _counter.MouseExited += OnUnhovered;
        Resized += QueueRedraw;
        Refresh();
    }

    public override void _Ready() => SetAnchorsAndOffsetsPreset(LayoutPreset.FullRect);

    public override void _ExitTree()
    {
        _player.Creature.PowerApplied -= OnPowerChanged;
        _player.Creature.PowerRemoved -= OnPowerChanged;
        _player.Creature.PowerIncreased -= OnPowerIncreased;
        _player.Creature.PowerDecreased -= OnPowerDecreased;
        _orb.Resized -= QueueRedraw;
        _counter.MouseEntered -= OnHovered;
        _counter.MouseExited -= OnUnhovered;
        Resized -= QueueRedraw;
        if (_showingManaTip) NHoverTipSet.Remove(_counter);
        _hovering = false;
        _showingManaTip = false;
    }

    private void OnPowerChanged(PowerModel power)
    {
        if (power is ErenilManaPower) Refresh();
    }

    private void OnPowerIncreased(PowerModel power, int amount, bool silent) => OnPowerChanged(power);
    private void OnPowerDecreased(PowerModel power, bool silent) => OnPowerChanged(power);
    private void Refresh()
    {
        Visible = _player.Creature.GetPowerAmount<ErenilManaPower>() > 0;
        RefreshHoverTips();
    }

    private void OnHovered()
    {
        _hovering = true;
        // Run after the counter's own hover handler, regardless of signal binding order.
        Callable.From(RefreshHoverTips).CallDeferred();
    }

    private void OnUnhovered()
    {
        _hovering = false;
        _showingManaTip = false;
    }

    private void RefreshHoverTips()
    {
        if (!_hovering || !IsInsideTree()) return;
        bool showMana = _player.Character is Erenil || ErenilResources.Mana(_player) > 0;
        if (showMana == _showingManaTip) return;

        IHoverTip energy = CounterHoverTip(_counter);
        IEnumerable<IHoverTip> tips = showMana
            ? [energy, HoverTipFactory.FromKeyword(ErenilKeywords.Mana)] : [energy];
        NHoverTipSet.Remove(_counter);
        _showingManaTip = NHoverTipSet.CreateAndShow(_counter, tips,
            HoverTip.GetHoverTipAlignment(_counter)) != null && showMana;
    }

    public override void _Draw()
    {
        var relative = GetGlobalTransform().AffineInverse() * _orb.GetGlobalTransform();
        Vector2 center = relative * (_orb.Size * 0.5f);
        float diameter = Mathf.Min(_orb.Size.X * relative.X.Length(), _orb.Size.Y * relative.Y.Length());
        float radius = diameter * 0.5f + 2f;
        DrawArc(center, radius, 0, Mathf.Tau, 128, new Color(0.55f, 0.16f, 1f, 0.2f), 20f, true);
        DrawArc(center, radius, 0, Mathf.Tau, 128, new Color(0.2f, 0.04f, 0.34f), 12f, true);
        DrawArc(center, radius, 0, Mathf.Tau, 128, new Color(0.66f, 0.3f, 1f), 8f, true);
        DrawArc(center, radius - 2f, 0, Mathf.Tau, 128, new Color(0.88f, 0.7f, 1f), 2f, true);
    }
}
