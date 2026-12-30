# Left Behind

**Category:** OSINT · **Points:** 250

> Reconstructed after the solve, from public web sources. The flag was already known; this is not a record of the path the team took.

## Challenge Overview

File: `you_cant_find.png` (a green ridge with a footpath, two people on top, a city on both sides).

> You are standing on the wrong road. The name on that board is a doorway, not a destination, and the door is shut. But doors open for those who know which last letter to change.
>
> Where the new name leads, travellers once knew the place by another name, short and rustic, spoken by grandfathers who never saw the new sign. Someone with a stamp and a signature decided it should no longer be called that and changed
>
> Flag format: `BYPASS_CTF{oldname_DDMMYYYY}`
>
> Don't forget the state where the organising club is based

## Initial Insight

The text describes an official renaming: an old short name, a new one, and a date. The state hint narrows the search to the organisers' state. BYPASS CTF is run from the Army Institute of Technology, Dighi Hills, Pune [1][2], so the state is Maharashtra.

## Approach

1. **Image.** The PNG has no text metadata and no trailing data. The hill was not identified, and no board is visible in the picture.
2. **Doorway and last letter (inference, unproven).** One reading: the organisers sit at **Dighi** Hills [2], and changing the last letter gives **Dighe**. It is not known which "road" or "board" the text means.
3. **The renaming.** A new Trans-Harbour line station in Navi Mumbai, Maharashtra, was called **Dighe**. It was renamed **Digha Gaon** after a state proposal that the Centre approved [3][4][5].
4. **The date.** A Sakal report dated **8 January 2024** says the name dispute was settled and describes the station's new name boards [6]. This matches `08012024`. No gazette or order bearing that date was found, so reading it as the date of the official change is an inference.
5. The station opened on 12 January 2024 [7], which is not the date the flag uses.

## Result

- Old name: Dighe
- New name: Digha Gaon (station code DIGH)
- Date: 08012024

## Flag

`BYPASS_CTF{Dighe_08012024}`

## Sources

1. https://unstop.com/competitions/bypass-ctf-solutions-2k25-army-institute-of-technology-ait-pune-1376722/amp (2025 edition, AIT Pune)
2. https://collegeevent.in/events/bypass-ctf-ait-pune (host: AIT, Dighi Hills, Pune)
3. https://www.freepressjournal.in/mumbai/thane-centre-approves-renaming-of-dighe-railway-station-to-digha-gaon
4. https://newsonair.gov.in/maharashtra-govt-approves-name-digha-gaon-railway-station-for-newly-constructed-railway-station-on-trans-harbour-line/ (state approval, 31 August 2023)
5. https://zeenews.india.com/marathi/mumbai/mumbai-local-digha-gaon-name-new-railway-station-thane-airoli-marathi-news/757255 (Marathi)
6. https://www.esakal.com/mumbai/todays-latest-marathi-news-mum24h57402-txt-navimumbai-20240108124635 (Marathi)
7. https://en.wikipedia.org/wiki/Digha_Gaon_railway_station
