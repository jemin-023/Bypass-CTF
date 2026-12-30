# What Silence Conceals

**Category:** OSINT · **Points:** 100

## Challenge Overview

A picture, `unknown_img.jpeg`, with a poem about silent streets and fallen memories that ends: only one word was left, "SURVIVE". The picture shows the head of a fierce guardian figure on a white museum plinth.

## Initial Insight

The one word left, `SURVIVE`, is a passphrase for data hidden in the picture.

## Approach

1. Extract the hidden message with steghide.
2. Find who published the same photo, and when.

## Key Derivation & Decryption

Stage 1 gives this message:

```
Wow ! You got here
Name the person who captured the image, the year and the country (abbreviation)
BYPASS_CTF{Name_Year_Country}
```

Stage 2 is search work, with no script. The photo looked like Japanese Buddhist sculpture, and it turned up among the photos that appear when searching a place in Google, at the Brooklyn Museum, posted by Bruce Culbreath. The listing showed "Photo - Dec 2023". The year 2023 was rejected, and 2024 worked.

## Decryption Script

The only command in our notes:

```
steghide extract -sf unknown_img.jpeg -p SURVIVE
```

## Result

Photographer Bruce Culbreath, year 2024, Brooklyn Museum in the United States.

## Flag

`BYPASS_CTF{Bruce_Culbreath_2024_USA}`

Confirmed on the board.
