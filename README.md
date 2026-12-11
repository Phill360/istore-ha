
# iStore Heat Pump (UNIVERS Cloud)

![release](https://img.shields.io/github/v/release/Phill360/istore-ha?style=flat-square&color=green)
![HACS](https://img.shields.io/badge/HACS-Custom-orange?style=flat-square)
![maintained](https://img.shields.io/badge/maintained-yes-brightgreen?style=flat-square)
![commit activity](https://img.shields.io/github/commit-activity/y/Phill360/istore-ha?style=flat-square)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)


## A Home Assistant custom integration for iStore Hot Water System (R290).
This community integration polls the iStore / UNIVERS cloud portal. Your heat pump
must have its compatible Wi-Fi module configured and already work in the UNIVERS
EMS app. An internet connection is required.

This is a fork of [kungbernard/istore-ha](https://github.com/kungbernard/istore-ha),
with the original MIT licence and attribution retained. Version **1.1.1** repairs
HACS packaging, manifest metadata, setup labels and installation instructions.
It retains the original token-based setup and entity identifiers. The minimum
declared Home Assistant version is 2026.12.0 for this initial fork release; live
device validation is still pending. See the [PR #12 review](docs/pr-12-review.md)
for the planned authentication improvements and issues found in that rewrite.

### Sample of Home Assistant Dashboard
<img src="images/dashboard.png" height="600">


## Features

### Live Monitoring
- Top temperature  
- Bottom temperature  
- Target temperature  
- TargetMin & TargetMax  
- Ambient / Coil / Suction temperature  
- Compressor status  
- System running state  
- Booster state  
- Work mode (Eco / Boost / Hybrid / etc.)  
- Timer 1 and Timer 2 schedules  
  - Enabled / disabled  
  - On / Off time  

---

## Controls
- Power ON/OFF  
- Booster ON/OFF  
- Timer enable switches and HH:MM schedule fields
- Device name

Target/minimum/maximum temperature values are monitored. Temperature number
controls are disabled in the upstream code and remain disabled in this release.

---

## Installation

### HACS (Recommended)


The [Home Assistant Community Store (HACS)](https://www.hacs.xyz/) is a custom integration that provides a UI to manage custom elements such as the iStore 290L Heat Pump in Home Assistant.
You first need to [install and configure](https://www.hacs.xyz/docs/use/) it before following these instructions below.

1. In Home Assistant open **HACS**
2. Click the **⋮** menu → **Custom repositories**
3. Add [https://github.com/Phill360/istore-ha](https://github.com/Phill360/istore-ha) with category **Integration**
4. Open **iStore Heat Pump (Cloud)** and download version **1.1.1** or later
5. Restart Home Assistant
6. Open **Settings → Devices & services → Add integration → iStore Heat Pump**

If HACS still lists the original repository, remove that repository entry before
adding the fork. If an earlier copy is already installed, back up your configuration
and replace it with this fork. Both use the same `istore_heatpump` domain; install
one copy only. Existing configured entries should be retained when replacing files.

The original v1.1.0 tag contains a root `hacs.json`, but its trailing comma makes
the JSON invalid. This fork fixes that file in a new release, so HACS does not
keep selecting the broken tag. It also replaces the upstream placeholder metadata.


### Manual
1. Download `istore-heatpump.zip` from [Releases](https://github.com/Phill360/istore-ha/releases)
2. Extract and copy `custom_components/istore_heatpump` to `/config/custom_components/istore_heatpump`
3. Restart Home Assistant


4. Go to:
Settings → Devices & Services → Add Integration → “iStore Heat Pump”

---

## Configuration

The integration requires 3 inputs:

| Field | Description |
|-------|-------------|
| access_token | From browser Network tab (`Bearer APP_PORTAL_S_...`) |
| parent_id | From asset-hierarchy API (`parentId`) |
| mdm_id | Device ID (`mdmId`, e.g. J8PqiKt2) |

Paste only the token value in the setup form, without `Bearer ` or quotation marks.
Keep it private and enter it directly in Home Assistant. Username/password setup
from PR #12 has not been merged into this release.


To acquire the above parameters, please follow the following steps:

1. Open a desktop web browser (eg. Google Chrome) and open the URL https://home.istore.net.au/

2. Right click on the web page (any white space), then click "Inspect", this opens the Developer Console

3. Go to "Network" tab in the Developer Console, then check the "Preserve log" box
   
![Step 3](images/step3.png)

4. Login using the same credential as the Univers EMS mobile app where you have setup to control the iStore R290 hot water system

5. After login to iStore, navigate to "Device Monitoring" on the left menu, the click on "Device Type" drop down, and choose "Water Heater"
   
![Step 5](images/step5.png)

6. Find the "asset-hierarchy" in the list below (in the Network tab of Developer Console) and click on it. Then select the "Response" tab on the right. Check on the json data where it should has "Res_WaterHeater", and under attributes, there's "mdmId" and "parentId". These are the mdm_id and parent_id. Note: if the asset-hierarchy doesn't have the mdmId and parentId, just refresh the web page and try again.
   
![Step 6](images/step6.png)

7. Click on "Application" tab on the top of the Developer Console, then expand "Local storage" -> "https://home.istore.net.au", and find the "access_token_key" on the right hand side list, the key should looks like APP_PORTAL_X_XXXXXXXXXX, this is the access_token.
    
![Step 7](images/step7.png)

### Keep the portal session valid

Logging out of the portal can invalidate the token. Close the browser tab without
logging out after obtaining it. This version does not refresh tokens automatically;
if the cloud rejects it later, obtain a fresh token and reconfigure the integration.

8. After acquire all the 3 parameters, you can now "Add Integration" in Home Assistant and add the iStore Heat Pump custom component using the 3 parameters.
   
![Step 8](images/step8.png)


---

## Sensors
| Entity | API Point | Description |
|--------|-----------|-------------|
| sensor.istore_top_temperature | WH.TopTemp | Tank top temperature |
| sensor.istore_bottom_temperature | WH.BottomTemp | Tank bottom temperature |
| sensor.istore_target_temperature | WH.TargetTemp | Current target temperature |
| sensor.istore_target_temperature_min | WH.TargetTempMin | Minimum target limit |
| sensor.istore_target_temperature_max | WH.TargetTempMax | Maximum target limit |
| sensor.istore_ambient_temperature | PUB_WH.EnvirTemp | Ambient temperature |
| sensor.istore_coil_temperature | PUB_WH.CoilTemp | Coil temperature |
| sensor.istore_suction_temperature | PUB_WH.SuctionTemp | Suction temperature |
| sensor.istore_compressor_status | PUB_WH.CompressorStatus | Compressor on/off |
| sensor.istore_booster_state | PUB_WH.Booster | Booster state (1=On, 2=Off) |
| sensor.istore_work_mode | PUB_WH.WorkMode | Work mode (Eco, Boost, Hybrid, etc.) |
| sensor.istore_timer1_on | PRI_RE_WH.Timer1On | Timer 1 enabled |
| sensor.istore_timer1_on_time | PRI_RE_WH.Timer1OnTime | Timer 1 ON time |
| sensor.istore_timer1_off | PRI_RE_WH.Timer1Off | Timer 1 disabled |
| sensor.istore_timer1_off_time | PRI_RE_WH.Timer1OffTime | Timer 1 OFF time |
| sensor.istore_timer2_on | PRI_RE_WH.Timer2On | Timer 2 enabled |
| sensor.istore_timer2_on_time | PRI_RE_WH.Timer2OnTime | Timer 2 ON time |
| sensor.istore_timer2_off | PRI_RE_WH.Timer2Off | Timer 2 disabled |
| sensor.istore_timer2_off_time | PRI_RE_WH.Timer2OffTime | Timer 2 OFF time |

---

## Notes

- Since this is using iStore API to control the hot water system, it will take up to 15 seconds for any changes (eg. On/Off, change temperature, Booster etc.)
- Sensor data are updated every 30 seconds
  - It uses the portal access token. Token lifetime is controlled by the cloud service; this release cannot guarantee that it will remain valid indefinitely.

---

## Disclaimer

This is a community-built integration and is not affiliated with iStore.
Use at your own risk.

