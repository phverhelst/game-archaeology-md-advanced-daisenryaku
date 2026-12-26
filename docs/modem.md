# The modem mode

`$FA000-$FFFFF`, two blocks. It only appears ("MODEM", title screen) if a Mega Modem answers on the EXT port (`$FA556`).

## Use

It is play by correspondence: end of turn, 送信 (*soushin*), sending of the save. The caller dials the number; the other leaves the screen open and the console picks up at the first ring. Each then chooses to send or receive, then a slot. After sending, you can talk on the handset. The numbers dialled are kept in the save memory (`$20FF09`).

All the screens also exist in English, if the console is not Japanese (bit 7 of `$A10001`).

## Protocol: verified between two emulated consoles

| Element | Value |
|---|---|
| Serial port | 1,200 bit/s (`$A1001F` = `$B0`) |
| Handshake | byte `$85` repeated, then the game code: 05,010, read in `$1C2` |
| Packet | 8 bytes, number in 7 bits |
| Correction | 4 bits per byte (`$FFD42`); one wrong bit is repaired (`$FFD56`): 60 trials out of 60 |
| Checksum | CRC-CCITT, table `$FFB32`, 256 values out of 256 |
| Cut | connection restored, resumed at the last confirmed position |
| Save | 10,880 bytes, 190 s |

Dialling (pulse or tone), tone detection and the carrier depend on the chip: they are only read in the code.

The program tests the sixth character of the code (`$1C5`) and changes behaviour if it is 0 or 1. It is probably a library shared by several games.

## A bug

The sender copies the save to `$FF4000` (`$FC040`). After a cut, the screen is redrawn and the decompressor (`$FA3A6`) writes its table at `$FF4400`. If byte 1,528 has not left yet, bytes 1,024 to 1,527 are sent wrong, with a correct checksum. The screen displays COMPLETE, and the game refuses the save received (`$119AA`). The original is not touched.

| Cut around byte | Wrong bytes | Accepted by the game |
|---|---|---|
| none | 0 | yes |
| 200, 800 | 504 | no |
| 1,600, 6,000 | 0 | yes |

## The test bench

`tests/test_modem.py` connects two emulated consoles. The chip is not emulated: its functions answer "line established" and the bytes pass from one queue to the other at 1,200 bit/s. Everything else is the original program. Nothing has been tried on a real Mega Modem.

```
python3 tests/test_modem.py ROM picture.png
```
