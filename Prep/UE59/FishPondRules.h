#pragma once

// Prototype, independent of UWorld. Only the surface pond uses these states.
// Suggested sequencing: south mechanism -> north winch -> drain completed.
// Persistent flags record available opportunities, not already-applied boss effects.
namespace JinCi
{
enum class PondPhase { Flooded, CrossingOpen, Draining, Exposed };
enum class PondAction { SouthMechanism, NorthWinch, FinishDrain, CollectWedge, ArmPillar };

struct PondProgress
{
    PondPhase Phase = PondPhase::Flooded;
    bool HasWedge = false;
    bool PillarReady = false;
};

struct PondRoutes
{
    bool CrossCourt;
    bool MainGate;
    bool Underground;
    bool UpperVent;
};

constexpr PondRoutes Routes(const PondProgress& State)
{
    const bool Exposed = State.Phase == PondPhase::Exposed;
    return { State.Phase != PondPhase::Flooded, Exposed, Exposed, Exposed };
}

// Only a successful state change can trigger a one-shot presentation event.
constexpr bool Apply(PondProgress& State, PondAction Input)
{
    switch (Input)
    {
    case PondAction::SouthMechanism:
        if (State.Phase != PondPhase::Flooded) return false;
        State.Phase = PondPhase::CrossingOpen;
        return true;
    case PondAction::NorthWinch:
        if (State.Phase != PondPhase::CrossingOpen) return false;
        State.Phase = PondPhase::Draining;
        return true;
    case PondAction::FinishDrain:
        if (State.Phase != PondPhase::Draining) return false;
        State.Phase = PondPhase::Exposed;
        return true;
    case PondAction::CollectWedge:
        if (!Routes(State).Underground || State.HasWedge) return false;
        State.HasWedge = true;
        return true;
    case PondAction::ArmPillar:
        if (!Routes(State).UpperVent || State.PillarReady) return false;
        State.PillarReady = true;
        return true;
    }
    return false;
}

// On loading a save made during the cinematic, reconcile the world to the final state.
constexpr PondProgress OnLoad(PondProgress State)
{
    if (State.Phase == PondPhase::Draining) State.Phase = PondPhase::Exposed;
    if (State.Phase != PondPhase::Exposed) State.HasWedge = State.PillarReady = false;
    return State;
}

constexpr bool IsDeepWaterFatal(const PondProgress& State, int ContinuousImmersionMs)
{
    return State.Phase != PondPhase::Exposed && ContinuousImmersionMs > 3000;
}
}
