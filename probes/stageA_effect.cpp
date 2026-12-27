// SPDX-License-Identifier: Apache-2.0
// SPDX-FileCopyrightText: 2026 Sehan64

// Stage A spike (M1b core-path isolation): effect layer + Transaction::setColor.
// No buffer, no BLAST, no Surface. Real AOSP android16-release headers.
// Start the Binder pool first. Hold the layer ~25s for a screenshot.
#include <gui/SurfaceComposerClient.h>
#include <gui/SurfaceControl.h>
#include <binder/ProcessState.h>
#include <utils/String8.h>
#include <math/vec3.h>
#include <cstdio>
#include <string>
#include <unistd.h>

using namespace android;

static_assert(sizeof(std::string) == 24, "std::string size drift");
static_assert(sizeof(std::vector<int>) == 24, "std::vector size drift");

int main() {
    printf("[stageA] sizeof(string)=%zu sizeof(vector<int>)=%zu sizeof(String8)=%zu sizeof(gui::LayerMetadata)=%zu\n",
           sizeof(std::string), sizeof(std::vector<int>), sizeof(String8), sizeof(gui::LayerMetadata));
    printf("[stageA] pid=%d uid=%d\n", (int)getpid(), (int)getuid());
    fflush(stdout);

    ProcessState::self()->startThreadPool();
    printf("[stageA] binder thread pool started\n"); fflush(stdout);

    sp<SurfaceComposerClient> client = SurfaceComposerClient::getDefault();
    printf("[stageA] client=%p\n", (void*)client.get()); fflush(stdout);
    if (!client) { printf("[stageA] FAIL no client\n"); return 1; }

    // Effect layer: eFXSurfaceEffect (0x20000) | eNoColorFill is set server-side
    // for effect layers; setColor fills it. Size 500x125 at (40,300).
    sp<SurfaceControl> layer = client->createSurface(
        String8("fps_overlay_stageA"), 500, 125, /*format=*/0 /*PIXEL_FORMAT_NONE*/,
        /*flags=*/0x20000 /*eFXSurfaceEffect*/);
    printf("[stageA] layer=%p id=%d\n", (void*)layer.get(), layer ? layer->getLayerId() : -1);
    fflush(stdout);
    if (!layer) { printf("[stageA] FAIL layer null\n"); return 1; }

    {
        SurfaceComposerClient::Transaction tx;
        half3 red(1.0f, 0.0f, 0.0f);
        tx.setLayer(layer, 2000000);
        tx.show(layer);
        tx.setPosition(layer, 40.f, 300.f);
        tx.setColor(layer, red);
        // Effect layers ignore createSurface w/h without a buffer; crop bounds the rect.
        tx.setCrop(layer, Rect(0, 0, 500, 125));
        status_t st = tx.apply();
        printf("[stageA] apply st=%d\n", (int)st); fflush(stdout);
        if (st != 0) { printf("[stageA] FAIL apply\n"); return 1; }
    }
    printf("[stageA] PASS visible red rect; holding 25s\n"); fflush(stdout);
    for (int i = 0; i < 25; ++i) sleep(1);
    printf("[stageA] exiting cleanly\n"); fflush(stdout);
    return 0;
}
