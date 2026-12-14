/* Generated from exact resident ARM1.82 native image descriptors.
 * Run tools/extract_performance_assets.py --check before building.
 * No bitmap payload is duplicated: these are validated ROM/RAM image addresses.
 * Native format2 is RGB565;0xf81f is the original transparency key. */
#ifndef PE_PERFORMANCE_NATIVE_ASSETS_H
#define PE_PERFORMANCE_NATIVE_ASSETS_H
#include <stdint.h>
typedef struct {uint32_t address;uint16_t width,height;} PeNativeAsset;
typedef struct {uint16_t x,y,w,h;} PeNativeROI;
#define PE_NATIVE_TRANSPARENT 0xf81fu
static const PeNativeAsset pe_asset_face_normal={0x0824a8d0u,80u,63u}; /* Native image 273 */
static const PeNativeAsset pe_asset_face_pressed={0x0824d030u,80u,63u}; /* Native image 274 */
static const PeNativeAsset pe_asset_digit_1={0x0850da90u,16u,20u}; /* Native image 833 */
static const PeNativeAsset pe_asset_digit_2={0x0850dd10u,16u,20u}; /* Native image 834 */
static const PeNativeAsset pe_asset_digit_4={0x0850e210u,16u,20u}; /* Native image 836 */
static const PeNativeAsset pe_asset_hotcue_label={0x083411f0u,104u,63u}; /* Native image 368 */
static const PeNativeAsset pe_asset_jump_label={0x083386b0u,104u,63u}; /* Native image 365 */
static const PeNativeROI pe_face_erase_call={23u,25u,32u,13u};
enum {PE_FACE_BACKGROUND_TILE_X=8u,PE_FACE_BACKGROUND_PERIOD=4u};
/* The word ROIs omit the connector rule to the right. */
static const PeNativeROI pe_asset_hotcue_label_roi={14u,27u,52u,8u};
static const PeNativeROI pe_asset_jump_label_roi={7u,27u,60u,8u};
#endif
