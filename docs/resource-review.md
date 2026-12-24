# What I already had

Before starting, I went through my other projects to see what could help. **Nothing in them was changed.** They were only read.

## Used here

### vimm-check

[vimm-check](https://github.com/NotRob-gif/vimm-check) is a PowerShell script that looks for traces of this same malware on a Windows PC.

| What it has | How it helped |
|---|---|
| 11 checks for what the malware leaves behind | Shows what the malware does to a visitor's PC, which is the harm behind risk R-06 |
| Links to Censys and StepSecurity | Both are in the [source list](../data/incident/sources.csv), and both were read again for this project |
| A warning that a clean result is not proof | The same rule applies to every detector here |

It is linked from the [incident write-up](incident-investigation.md) for people who downloaded something.

### sos-steganography

[sos-steganography](https://github.com/NotRob-gif/sos-steganography) hides messages in ordinary text and then tries to catch itself doing it. The topic is different, but the testing habits carry over:

- Fixed seeds, so anyone can get the same numbers
- Grading a detector only on data it has never seen
- Giving a range, not one perfect number

It also taught the most useful warning for this project. With its easiest clues removed, that detector caught one size of hidden message **100 percent** of the time in made-up text and only **39 percent** in real books. The detection tests here use made-up data too, so their scores are probably too kind.

## Not used

My game patches, game fixes, and C++ practice projects have nothing to do with this one.

## Ideas for later

Neither one is done. The first would mean changing another project.

- **Give vimm-check a data file.** Its list of malware traces sits inside the script. In a separate file, it could be updated without touching the code, and this project could read the same list.
- **Try the page reader on real pages.** Public web archives could show how messy real edits are, the way real books did for sos-steganography.
