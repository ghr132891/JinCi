#pragma once

namespace JinCi
{
// A system interruption and a manual pause have different hold semantics.
// The first neutral sample only re-arms the device, never confirms a menu.
struct InputRecovery
{
    bool Inactive=false, RequestPause=false;
    bool WaitKeys=false, WaitPad=false, Disconnected=false;

    void Activation(bool Active)
    {
        if (Inactive==!Active) return;
        Inactive=!Active;
        RequestPause|=Inactive; // A fast loss/return pair can occur between ticks.
        WaitKeys=WaitPad=true;
    }

    void Device(bool Connected)
    {
        Disconnected=!Connected;
        WaitPad=true;
        if (!Connected) RequestPause=WaitKeys=true;
    }

    bool AcceptKeys(bool Busy)
    {
        if (Inactive || RequestPause) return false;
        if (!WaitKeys) return true;
        WaitKeys=Busy;
        return false;
    }

    bool AcceptPad(bool Busy)
    {
        if (Inactive || RequestPause || Disconnected) return false;
        if (!WaitPad) return true;
        WaitPad=Busy;
        return false;
    }
};
}
