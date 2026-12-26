#!/usr/bin/env python3
"""Builds the EC Photo Shrink iPhone Shortcut (unsigned).

Pick photos, each one is cut to 3000px on the long edge, saved as a JPEG and put in the
AroFlo album, ready to upload from the AroFlo app. The originals are left alone.

Run: python3 shortcuts/ec_photo_shrink.py <output file>
iPhones only take signed Shortcuts, so the output then has to go through
`shortcuts sign --mode anyone` on a Mac. "EC Photo Shrink.shortcut" in this folder is the signed one.
"""
import plistlib
import sys
import uuid

VERSION = "1.0"
LONG_EDGE = 3000     # px, plenty to zoom in on a label
QUALITY = 0.7        # JPEG quality, 0 to 1
ALBUM = "AroFlo"     # has to exist in Photos first


def uid(name):
    # same ids every build, so the file only changes when the steps do
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "ec-photo-shrink/" + name)).upper()


def step(action, **params):
    return {"WFWorkflowActionIdentifier": "is.workflow.actions." + action,
            "WFWorkflowActionParameters": params}


def token(name, label):
    return {"OutputUUID": uid(name), "Type": "ActionOutput", "OutputName": label}


def attach(value):
    return {"Value": value, "WFSerializationType": "WFTextTokenAttachment"}


def build():
    steps = [
        step("comment", WFCommentActionText=(
            "EC Photo Shrink " + VERSION + ". Shrinks the photos you pick and saves them to the "
            + ALBUM + " album. Your originals are left alone. Make an album called " + ALBUM
            + " in Photos before the first run.")),
        step("selectphoto", UUID=uid("pick"), WFSelectMultiplePhotos=True,
             WFPhotoPickerTypes=["Images", "Live Photos"]),
        # one at a time, so a big batch doesn't run the phone out of memory
        step("repeat.each", GroupingIdentifier=uid("loop"), WFControlFlowMode=0,
             WFInput=attach(token("pick", "Photos"))),
        step("image.resize", UUID=uid("resize"), WFImageResizeKey="Longest Edge",
             WFImageResizeLength=str(LONG_EDGE),
             WFImage=attach({"Type": "Variable", "VariableName": "Repeat Item"})),
        step("image.convert", UUID=uid("convert"), WFImageFormat="JPEG",
             WFImageCompressionQuality=QUALITY, WFImagePreserveMetadata=True,
             WFInput=attach(token("resize", "Resized Image"))),
        step("savetocameraroll", UUID=uid("save"), WFCameraRollSelectedGroup=ALBUM,
             WFInput=attach(token("convert", "Converted Image"))),
        step("repeat.each", GroupingIdentifier=uid("loop"), WFControlFlowMode=2,
             UUID=uid("loopend")),
        step("count", UUID=uid("count"), WFCountType="Items",
             Input=attach(token("pick", "Photos"))),
        step("notification", WFNotificationActionTitle="EC Photo Shrink",
             WFNotificationActionBody={
                 "Value": {"string": "\ufffc done. They're in the " + ALBUM + " album.",
                           "attachmentsByRange": {"{0, 1}": token("count", "Count")}},
                 "WFSerializationType": "WFTextTokenString"},
             WFNotificationActionSound=False),
    ]
    return {
        "WFWorkflowName": "EC Photo Shrink",
        "WFWorkflowActions": steps,
        "WFWorkflowClientVersion": "2607.0.3",
        "WFWorkflowMinimumClientVersion": 900,
        "WFWorkflowMinimumClientVersionString": "900",
        "WFWorkflowHasOutputFallback": False,
        "WFWorkflowHasShortcutInputVariables": False,
        "WFWorkflowIcon": {"WFWorkflowIconGlyphNumber": 59692,
                           "WFWorkflowIconStartColor": 463140863},
        "WFWorkflowImportQuestions": [],
        "WFWorkflowInputContentItemClasses": [],
        "WFWorkflowOutputContentItemClasses": [],
        "WFWorkflowTypes": [],
        "WFQuickActionSurfaces": [],
    }


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "ec-photo-shrink-unsigned.shortcut"
    with open(out, "wb") as f:
        plistlib.dump(build(), f, fmt=plistlib.FMT_BINARY)
    print("wrote", out)
