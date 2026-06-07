"""
mbsEditor — prepare a RASAero rocket file by editing its XML directly.

A RASAero ".CDX1" file is just XML: every parameter is a named tag, e.g.
    <Fin>
        <Chord>15</Chord>          <- root chord
        <Span>7</Span>
        <SweepDistance>9</SweepDistance>
        <TipChord>5</TipChord>
    </Fin>

Instead of driving the RASAero GUI to type each fin value, we load the file, set the values we care about by *tag name*, and
write out a new ready-to-load file. The clicker then only has to open that file.

Layout of the rocket files used here (see Resources/MBS_43_A.CDX1):
    RocketDesign
        NoseCone
        BodyTube              <- upper tube, no fins
        BodyTube  -> Fin      <- SUSTAINER fins live here
        Booster   -> Fin      <- BOOSTER fins live here
    SimulationList
        Simulation
            SustainerIgnitionDelay

Editing by tag (not by line number, like the old version) means the code keeps
working even if the file's spacing or line order changes.
"""

import pathlib
import xml.etree.ElementTree as ET

_FIN_TAGS = ("Chord", "Span", "TipChord", "SweepDistance")


def _set_fin(finElement, finParams):
    """Write (rootChord, span, tipChord, sweep) into a <Fin> element."""
    if finElement is None:
        raise ValueError("Could not find the requested <Fin> element in the template.")
    rootChord, span, tipChord, sweep = finParams
    finElement.find("Chord").text = str(rootChord)
    finElement.find("Span").text = str(span)
    finElement.find("TipChord").text = str(tipChord)
    finElement.find("SweepDistance").text = str(sweep)


def _findSustainerFin(rocketDesign):
    """The sustainer fins are the <Fin> inside a <BodyTube> (vs. the Booster)."""
    sustainerFin = None
    for bodyTube in rocketDesign.findall("BodyTube"):
        fin = bodyTube.find("Fin")
        if fin is not None:
            sustainerFin = fin
    return sustainerFin


def editRocket(
    templatePath, outputPath, boosterFinParams, sustainerFinParams, ignitionDelay=None
):
    """
    Load a RASAero .CDX1 template, set the booster and sustainer fin geometry
    (and optionally the sustainer ignition delay), and write a NEW .CDX1 file.

        Parameters:
            templatePath (str | Path): the .CDX1 file to read (left unchanged)
            outputPath   (str | Path): where to write the edited .CDX1
            boosterFinParams   (seq): (rootChord, span, tipChord, sweep)
            sustainerFinParams (seq): (rootChord, span, tipChord, sweep)
            ignitionDelay (float, optional): sustainer ignition delay; left as-is
                if None

        Returns:
            pathlib.Path to the written file
    """
    tree = ET.parse(templatePath)
    root = tree.getroot()
    rocketDesign = root.find("RocketDesign")

    _set_fin(_findSustainerFin(rocketDesign), sustainerFinParams)
    _set_fin(rocketDesign.find("Booster/Fin"), boosterFinParams)

    if ignitionDelay is not None:
        simulation = root.find("SimulationList/Simulation")
        simulation.find("SustainerIgnitionDelay").text = str(ignitionDelay)

    outputPath = pathlib.Path(outputPath)
    outputPath.parent.mkdir(parents=True, exist_ok=True)
    tree.write(outputPath, encoding="unicode")
    return outputPath


if __name__ == "__main__":

    base = pathlib.Path(__file__).resolve().parent
    template = base / "Resources" / "MBS_43_A.CDX1"
    output = base / "Temp" / "generated_rocket.CDX1"

    # (rootChord, span, tipChord, sweep)
    written = editRocket(
        template,
        output,
        boosterFinParams=(15, 7, 5, 9),
        sustainerFinParams=(15, 7, 5, 9),
        ignitionDelay=20,
    )
    print(f"Wrote edited rocket to {written}")
