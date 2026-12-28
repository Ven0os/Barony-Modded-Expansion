// Adaptateur minimal : expose l'API C++ utilisee par Barony au-dessus de l'API C
// exportee par le fmod.dll (2.02.14) livre avec le jeu. Ecrit pour MinGW, qui ne
// peut pas lier les symboles C++ de MSVC. Ne contient que ce dont le jeu a besoin.
#pragma once

#define F_CALL __stdcall
#define F_CALLBACK __stdcall
#define F_API __stdcall

#define FMOD_VERSION 0x00020214

typedef int FMOD_BOOL;
typedef unsigned int FMOD_MODE;
typedef unsigned int FMOD_INITFLAGS;
typedef unsigned int FMOD_TIMEUNIT;
typedef unsigned int FMOD_DRIVER_STATE;

struct FMOD_SYSTEM;
struct FMOD_SOUND;
struct FMOD_CHANNELCONTROL;
struct FMOD_CHANNEL;
struct FMOD_CHANNELGROUP;
struct FMOD_SOUNDGROUP;
struct FMOD_DSP;
struct FMOD_DSPCONNECTION;
struct FMOD_SYNCPOINT;
struct FMOD_ASYNCREADINFO;

enum FMOD_RESULT : int
{
	FMOD_OK = 0,
	FMOD_ERR_CHANNEL_STOLEN = 3,
	FMOD_ERR_INVALID_HANDLE = 30,
	FMOD_ERR_INVALID_PARAM = 31,
	FMOD_ERR_RECORD_DISCONNECTED = 80,
	FMOD_RESULT_FORCEINT = 65536
};

#define FMOD_INIT_NORMAL                 0x00000000
#define FMOD_INIT_STREAM_FROM_UPDATE     0x00000001
#define FMOD_INIT_MIX_FROM_UPDATE        0x00000002
#define FMOD_INIT_3D_RIGHTHANDED         0x00000004
#define FMOD_INIT_PROFILE_ENABLE         0x00010000
#define FMOD_INIT_VOL0_BECOMES_VIRTUAL   0x00020000
#define FMOD_INIT_THREAD_UNSAFE          0x00100000
#define FMOD_INIT_PROFILE_METER_ALL      0x00200000

#define FMOD_DRIVER_STATE_CONNECTED      0x00000001
#define FMOD_DRIVER_STATE_DEFAULT        0x00000002

#define FMOD_TIMEUNIT_MS                 0x00000001
#define FMOD_TIMEUNIT_PCM                0x00000002
#define FMOD_TIMEUNIT_PCMBYTES           0x00000004
#define FMOD_TIMEUNIT_RAWBYTES           0x00000008

#define FMOD_DEFAULT                     0x00000000
#define FMOD_LOOP_OFF                    0x00000001
#define FMOD_LOOP_NORMAL                 0x00000002
#define FMOD_LOOP_BIDI                   0x00000004
#define FMOD_2D                          0x00000008
#define FMOD_3D                          0x00000010
#define FMOD_CREATESTREAM                0x00000080
#define FMOD_CREATESAMPLE                0x00000100
#define FMOD_CREATECOMPRESSEDSAMPLE      0x00000200
#define FMOD_OPENUSER                    0x00000400
#define FMOD_OPENMEMORY                  0x00000800
#define FMOD_OPENRAW                     0x00001000
#define FMOD_OPENONLY                    0x00002000
#define FMOD_ACCURATETIME                0x00004000
#define FMOD_NONBLOCKING                 0x00010000
#define FMOD_3D_HEADRELATIVE             0x00040000
#define FMOD_3D_WORLDRELATIVE            0x00080000
#define FMOD_3D_INVERSEROLLOFF           0x00100000
#define FMOD_3D_LINEARROLLOFF            0x00200000
#define FMOD_3D_CUSTOMROLLOFF            0x04000000
#define FMOD_LOWMEM                      0x08000000
typedef unsigned int FMOD_CHANNELMASK;

enum FMOD_SPEAKERMODE : int
{
	FMOD_SPEAKERMODE_DEFAULT, FMOD_SPEAKERMODE_RAW, FMOD_SPEAKERMODE_MONO, FMOD_SPEAKERMODE_STEREO,
	FMOD_SPEAKERMODE_QUAD, FMOD_SPEAKERMODE_SURROUND, FMOD_SPEAKERMODE_5POINT1, FMOD_SPEAKERMODE_7POINT1,
	FMOD_SPEAKERMODE_7POINT1POINT4, FMOD_SPEAKERMODE_MAX
};

enum FMOD_SOUND_FORMAT : int
{
	FMOD_SOUND_FORMAT_NONE, FMOD_SOUND_FORMAT_PCM8, FMOD_SOUND_FORMAT_PCM16, FMOD_SOUND_FORMAT_PCM24,
	FMOD_SOUND_FORMAT_PCM32, FMOD_SOUND_FORMAT_PCMFLOAT, FMOD_SOUND_FORMAT_BITSTREAM
};

enum FMOD_SOUND_TYPE : int { FMOD_SOUND_TYPE_UNKNOWN = 0, FMOD_SOUND_TYPE_OGGVORBIS = 10, FMOD_SOUND_TYPE_WAV = 15 };

enum FMOD_OPENSTATE : int
{
	FMOD_OPENSTATE_READY, FMOD_OPENSTATE_LOADING, FMOD_OPENSTATE_ERROR, FMOD_OPENSTATE_CONNECTING,
	FMOD_OPENSTATE_BUFFERING, FMOD_OPENSTATE_SEEKING, FMOD_OPENSTATE_PLAYING, FMOD_OPENSTATE_SETPOSITION
};

enum FMOD_CHANNELCONTROL_TYPE : int { FMOD_CHANNELCONTROL_CHANNEL, FMOD_CHANNELCONTROL_CHANNELGROUP };

enum FMOD_CHANNELCONTROL_CALLBACK_TYPE : int
{
	FMOD_CHANNELCONTROL_CALLBACK_END, FMOD_CHANNELCONTROL_CALLBACK_VIRTUALVOICE,
	FMOD_CHANNELCONTROL_CALLBACK_SYNCPOINT, FMOD_CHANNELCONTROL_CALLBACK_OCCLUSION
};

enum FMOD_CHANNELCONTROL_DSP_INDEX : int
{
	FMOD_CHANNELCONTROL_DSP_HEAD = -1, FMOD_CHANNELCONTROL_DSP_FADER = -2, FMOD_CHANNELCONTROL_DSP_TAIL = -3
};

enum FMOD_DSP_TYPE : int
{
	FMOD_DSP_TYPE_UNKNOWN = 0, FMOD_DSP_TYPE_FADER = 7, FMOD_DSP_TYPE_NORMALIZE = 10, FMOD_DSP_TYPE_LIMITER = 11,
	FMOD_DSP_TYPE_COMPRESSOR = 18, FMOD_DSP_TYPE_SFXREVERB = 19, FMOD_DSP_TYPE_THREE_EQ = 28, FMOD_DSP_TYPE_TRANSCEIVER = 34
};

enum { FMOD_DSP_THREE_EQ_LOWGAIN, FMOD_DSP_THREE_EQ_MIDGAIN, FMOD_DSP_THREE_EQ_HIGHGAIN, FMOD_DSP_THREE_EQ_LOWCROSSOVER, FMOD_DSP_THREE_EQ_HIGHCROSSOVER };
enum { FMOD_DSP_FADER_GAIN, FMOD_DSP_FADER_OVERALL_GAIN };
enum { FMOD_DSP_NORMALIZE_FADETIME, FMOD_DSP_NORMALIZE_THRESHOLD, FMOD_DSP_NORMALIZE_MAXAMP };
enum { FMOD_DSP_LIMITER_RELEASETIME, FMOD_DSP_LIMITER_CEILING, FMOD_DSP_LIMITER_MAXIMIZERGAIN, FMOD_DSP_LIMITER_MODE };
enum { FMOD_DSP_TRANSCEIVER_TRANSMIT, FMOD_DSP_TRANSCEIVER_GAIN, FMOD_DSP_TRANSCEIVER_CHANNEL, FMOD_DSP_TRANSCEIVER_TRANSMITSPEAKERMODE };
enum
{
	FMOD_DSP_SFXREVERB_DECAYTIME, FMOD_DSP_SFXREVERB_EARLYDELAY, FMOD_DSP_SFXREVERB_LATEDELAY,
	FMOD_DSP_SFXREVERB_HFREFERENCE, FMOD_DSP_SFXREVERB_HFDECAYRATIO, FMOD_DSP_SFXREVERB_DIFFUSION,
	FMOD_DSP_SFXREVERB_DENSITY, FMOD_DSP_SFXREVERB_LOWSHELFFREQUENCY, FMOD_DSP_SFXREVERB_LOWSHELFGAIN,
	FMOD_DSP_SFXREVERB_HIGHCUT, FMOD_DSP_SFXREVERB_EARLYLATEMIX, FMOD_DSP_SFXREVERB_WETLEVEL,
	FMOD_DSP_SFXREVERB_DRYLEVEL
};

struct FMOD_VECTOR { float x, y, z; };
struct FMOD_GUID { unsigned int Data1; unsigned short Data2; unsigned short Data3; unsigned char Data4[8]; };
struct FMOD_DSP_METERING_INFO { int numsamples; float peaklevel[32]; float rmslevel[32]; short numchannels; };

struct FMOD_REVERB_PROPERTIES
{
	float DecayTime, EarlyDelay, LateDelay, HFReference, HFDecayRatio, Diffusion, Density;
	float LowShelfFrequency, LowShelfGain, HighCut, EarlyLateMix, WetLevel;
};

#define FMOD_PRESET_OFF              {  1000,    7,  11, 5000, 100, 100, 100, 250, 0,    20,  96, -80.0f }
#define FMOD_PRESET_GENERIC          {  1500,    7,  11, 5000,  83, 100, 100, 250, 0, 14500,  96,  -8.0f }
#define FMOD_PRESET_PADDEDCELL       {   170,    1,   2, 5000,  10, 100, 100, 250, 0,   160,  84,  -7.8f }
#define FMOD_PRESET_ROOM             {   400,    2,   3, 5000,  83, 100, 100, 250, 0,  6050,  88,  -9.4f }
#define FMOD_PRESET_BATHROOM         {  1500,    7,  11, 5000,  54, 100,  60, 250, 0,  2900,  83,   0.5f }
#define FMOD_PRESET_LIVINGROOM       {   500,    3,   4, 5000,  10, 100, 100, 250, 0,   160,  58, -19.0f }
#define FMOD_PRESET_STONEROOM        {  2300,   12,  17, 5000,  64, 100, 100, 250, 0,  7800,  71,  -8.5f }
#define FMOD_PRESET_AUDITORIUM       {  4300,   20,  30, 5000,  59, 100, 100, 250, 0,  5850,  64, -11.7f }
#define FMOD_PRESET_CONCERTHALL      {  3900,   20,  29, 5000,  70, 100, 100, 250, 0,  5650,  80,  -9.8f }
#define FMOD_PRESET_CAVE             {  2900,   15,  22, 5000, 100, 100, 100, 250, 0, 20000,  59, -11.3f }
#define FMOD_PRESET_ARENA            {  7200,   20,  30, 5000,  33, 100, 100, 250, 0,  4500,  80,  -9.6f }
#define FMOD_PRESET_HANGAR           { 10000,   20,  30, 5000,  23, 100, 100, 250, 0,  3400,  72,  -7.4f }
#define FMOD_PRESET_CARPETTEDHALLWAY {   300,    2,  30, 5000,  10, 100, 100, 250, 0,   500,  56, -24.0f }
#define FMOD_PRESET_HALLWAY          {  1500,    7,  11, 5000,  59, 100, 100, 250, 0,  7800,  87,  -5.5f }
#define FMOD_PRESET_STONECORRIDOR    {   270,   13,  20, 5000,  79, 100, 100, 250, 0,  9000,  86,  -6.0f }
#define FMOD_PRESET_ALLEY            {  1500,    7,  11, 5000,  86, 100, 100, 250, 0,  8300,  80,  -9.8f }
#define FMOD_PRESET_FOREST           {  1500,  162,  88, 5000,  54,  79, 100, 250, 0,   760,  94, -12.3f }
#define FMOD_PRESET_CITY             {  1500,    7,  11, 5000,  67,  50, 100, 250, 0,  4050,  66, -26.0f }
#define FMOD_PRESET_MOUNTAINS        {  1500,  300, 100, 5000,  21,  27, 100, 250, 0,  1220,  82, -24.0f }
#define FMOD_PRESET_QUARRY           {  1500,   61,  25, 5000,  83, 100, 100, 250, 0,  3400, 100,  -5.0f }
#define FMOD_PRESET_PLAIN            {  1500,  179, 100, 5000,  50,  21, 100, 250, 0,  1670,  65, -28.0f }
#define FMOD_PRESET_PARKINGLOT       {  1700,    8,  12, 5000, 100, 100, 100, 250, 0, 20000,  56, -19.5f }
#define FMOD_PRESET_SEWERPIPE        {  2800,   14,  21, 5000,  14,  80,  60, 250, 0,  3400,  66,   1.2f }
#define FMOD_PRESET_UNDERWATER       {  1500,    7,  11, 5000,  10, 100, 100, 250, 0,   500,  92,   7.0f }

typedef FMOD_RESULT (F_CALLBACK *FMOD_SOUND_PCMREAD_CALLBACK)(FMOD_SOUND* sound, void* data, unsigned int datalen);
typedef FMOD_RESULT (F_CALLBACK *FMOD_SOUND_PCMSETPOS_CALLBACK)(FMOD_SOUND* sound, int subsound, unsigned int position, FMOD_TIMEUNIT postype);
typedef FMOD_RESULT (F_CALLBACK *FMOD_SOUND_NONBLOCK_CALLBACK)(FMOD_SOUND* sound, FMOD_RESULT result);
typedef FMOD_RESULT (F_CALLBACK *FMOD_CHANNELCONTROL_CALLBACK)(FMOD_CHANNELCONTROL* cc, FMOD_CHANNELCONTROL_TYPE type,
	FMOD_CHANNELCONTROL_CALLBACK_TYPE cbtype, void* data1, void* data2);

struct FMOD_CREATESOUNDEXINFO
{
	int cbsize;
	unsigned int length;
	unsigned int fileoffset;
	int numchannels;
	int defaultfrequency;
	FMOD_SOUND_FORMAT format;
	unsigned int decodebuffersize;
	int initialsubsound;
	int numsubsounds;
	int* inclusionlist;
	int inclusionlistnum;
	FMOD_SOUND_PCMREAD_CALLBACK pcmreadcallback;
	FMOD_SOUND_PCMSETPOS_CALLBACK pcmsetposcallback;
	FMOD_SOUND_NONBLOCK_CALLBACK nonblockcallback;
	const char* dlsname;
	const char* encryptionkey;
	int maxpolyphony;
	void* userdata;
	FMOD_SOUND_TYPE suggestedsoundtype;
	void* fileuseropen;
	void* fileuserclose;
	void* fileuserread;
	void* fileuserseek;
	void* fileuserasyncread;
	void* fileuserasynccancel;
	void* fileuserdata;
	int filebuffersize;
	int channelorder;
	FMOD_SOUNDGROUP* initialsoundgroup;
	unsigned int initialseekposition;
	FMOD_TIMEUNIT initialseekpostype;
	int ignoresetfilesystem;
	unsigned int audioqueuepolicy;
	unsigned int minmidigranularity;
	int nonblockthreadid;
	FMOD_GUID* fsbguid;
};

struct FMOD_ADVANCEDSETTINGS
{
	int cbSize;
	int maxMPEGCodecs;
	int maxADPCMCodecs;
	int maxXMACodecs;
	int maxVorbisCodecs;
	int maxAT9Codecs;
	int maxFADPCMCodecs;
	int maxPCMCodecs;
	int ASIONumChannels;
	char** ASIOChannelList;
	int* ASIOSpeakerList;
	float vol0virtualvol;
	unsigned int defaultDecodeBufferSize;
	unsigned short profilePort;
	unsigned int geometryMaxFadeTime;
	float distanceFilterCenterFreq;
	int reverb3Dinstance;
	int DSPBufferPoolSize;
	int resamplerMethod;
	unsigned int randomSeed;
	int maxConvolutionThreads;
	int maxOpusCodecs;
};

#define FC extern "C" FMOD_RESULT F_API
FC FMOD_System_Create(FMOD_SYSTEM**, unsigned int);
FC FMOD_System_Release(FMOD_SYSTEM*);
FC FMOD_System_Init(FMOD_SYSTEM*, int, FMOD_INITFLAGS, void*);
FC FMOD_System_Close(FMOD_SYSTEM*);
FC FMOD_System_Update(FMOD_SYSTEM*);
FC FMOD_System_GetVersion(FMOD_SYSTEM*, unsigned int*);
FC FMOD_System_CreateSound(FMOD_SYSTEM*, const char*, FMOD_MODE, FMOD_CREATESOUNDEXINFO*, FMOD_SOUND**);
FC FMOD_System_CreateStream(FMOD_SYSTEM*, const char*, FMOD_MODE, FMOD_CREATESOUNDEXINFO*, FMOD_SOUND**);
FC FMOD_System_CreateDSPByType(FMOD_SYSTEM*, FMOD_DSP_TYPE, FMOD_DSP**);
FC FMOD_System_CreateChannelGroup(FMOD_SYSTEM*, const char*, FMOD_CHANNELGROUP**);
FC FMOD_System_GetMasterChannelGroup(FMOD_SYSTEM*, FMOD_CHANNELGROUP**);
FC FMOD_System_PlaySound(FMOD_SYSTEM*, FMOD_SOUND*, FMOD_CHANNELGROUP*, FMOD_BOOL, FMOD_CHANNEL**);
FC FMOD_System_GetNumDrivers(FMOD_SYSTEM*, int*);
FC FMOD_System_GetDriverInfo(FMOD_SYSTEM*, int, char*, int, FMOD_GUID*, int*, FMOD_SPEAKERMODE*, int*);
FC FMOD_System_SetDriver(FMOD_SYSTEM*, int);
FC FMOD_System_GetDriver(FMOD_SYSTEM*, int*);
FC FMOD_System_SetSoftwareChannels(FMOD_SYSTEM*, int);
FC FMOD_System_SetSoftwareFormat(FMOD_SYSTEM*, int, FMOD_SPEAKERMODE, int);
FC FMOD_System_GetSoftwareFormat(FMOD_SYSTEM*, int*, FMOD_SPEAKERMODE*, int*);
FC FMOD_System_SetDSPBufferSize(FMOD_SYSTEM*, unsigned int, int);
FC FMOD_System_GetDSPBufferSize(FMOD_SYSTEM*, unsigned int*, int*);
FC FMOD_System_SetAdvancedSettings(FMOD_SYSTEM*, FMOD_ADVANCEDSETTINGS*);
FC FMOD_System_GetAdvancedSettings(FMOD_SYSTEM*, FMOD_ADVANCEDSETTINGS*);
FC FMOD_System_Set3DSettings(FMOD_SYSTEM*, float, float, float);
FC FMOD_System_Set3DNumListeners(FMOD_SYSTEM*, int);
FC FMOD_System_Set3DListenerAttributes(FMOD_SYSTEM*, int, const FMOD_VECTOR*, const FMOD_VECTOR*, const FMOD_VECTOR*, const FMOD_VECTOR*);
FC FMOD_System_Get3DListenerAttributes(FMOD_SYSTEM*, int, FMOD_VECTOR*, FMOD_VECTOR*, FMOD_VECTOR*, FMOD_VECTOR*);
FC FMOD_System_SetReverbProperties(FMOD_SYSTEM*, int, const FMOD_REVERB_PROPERTIES*);
FC FMOD_System_GetChannelsPlaying(FMOD_SYSTEM*, int*, int*);
FC FMOD_System_GetRecordNumDrivers(FMOD_SYSTEM*, int*, int*);
FC FMOD_System_GetRecordDriverInfo(FMOD_SYSTEM*, int, char*, int, FMOD_GUID*, int*, FMOD_SPEAKERMODE*, int*, FMOD_DRIVER_STATE*);
FC FMOD_System_GetRecordPosition(FMOD_SYSTEM*, int, unsigned int*);
FC FMOD_System_RecordStart(FMOD_SYSTEM*, int, FMOD_SOUND*, FMOD_BOOL);
FC FMOD_System_RecordStop(FMOD_SYSTEM*, int);
FC FMOD_System_IsRecording(FMOD_SYSTEM*, int, FMOD_BOOL*);

FC FMOD_Sound_Release(FMOD_SOUND*);
FC FMOD_Sound_Lock(FMOD_SOUND*, unsigned int, unsigned int, void**, void**, unsigned int*, unsigned int*);
FC FMOD_Sound_Unlock(FMOD_SOUND*, void*, void*, unsigned int, unsigned int);
FC FMOD_Sound_Set3DMinMaxDistance(FMOD_SOUND*, float, float);
FC FMOD_Sound_GetName(FMOD_SOUND*, char*, int);
FC FMOD_Sound_GetLength(FMOD_SOUND*, unsigned int*, FMOD_TIMEUNIT);
FC FMOD_Sound_GetOpenState(FMOD_SOUND*, FMOD_OPENSTATE*, unsigned int*, FMOD_BOOL*, FMOD_BOOL*);
FC FMOD_Sound_GetNumSyncPoints(FMOD_SOUND*, int*);
FC FMOD_Sound_GetSyncPoint(FMOD_SOUND*, int, FMOD_SYNCPOINT**);
FC FMOD_Sound_GetSyncPointInfo(FMOD_SOUND*, FMOD_SYNCPOINT*, char*, int, unsigned int*, FMOD_TIMEUNIT);
FC FMOD_Sound_AddSyncPoint(FMOD_SOUND*, unsigned int, FMOD_TIMEUNIT, const char*, FMOD_SYNCPOINT**);
FC FMOD_Sound_DeleteSyncPoint(FMOD_SOUND*, FMOD_SYNCPOINT*);
FC FMOD_Sound_SetMode(FMOD_SOUND*, FMOD_MODE);
FC FMOD_Sound_SetLoopCount(FMOD_SOUND*, int);
FC FMOD_Sound_GetFormat(FMOD_SOUND*, FMOD_SOUND_TYPE*, FMOD_SOUND_FORMAT*, int*, int*);
FC FMOD_Sound_GetDefaults(FMOD_SOUND*, float*, int*);
FC FMOD_Sound_GetUserData(FMOD_SOUND*, void**);
FC FMOD_Sound_SetUserData(FMOD_SOUND*, void*);

FC FMOD_DSP_Release(FMOD_DSP*);
FC FMOD_DSP_SetActive(FMOD_DSP*, FMOD_BOOL);
FC FMOD_DSP_GetActive(FMOD_DSP*, FMOD_BOOL*);
FC FMOD_DSP_SetBypass(FMOD_DSP*, FMOD_BOOL);
FC FMOD_DSP_GetBypass(FMOD_DSP*, FMOD_BOOL*);
FC FMOD_DSP_SetWetDryMix(FMOD_DSP*, float, float, float);
FC FMOD_DSP_Reset(FMOD_DSP*);
FC FMOD_DSP_SetParameterFloat(FMOD_DSP*, int, float);
FC FMOD_DSP_SetParameterInt(FMOD_DSP*, int, int);
FC FMOD_DSP_SetParameterBool(FMOD_DSP*, int, FMOD_BOOL);
FC FMOD_DSP_GetParameterFloat(FMOD_DSP*, int, float*, char*, int);
FC FMOD_DSP_GetParameterInt(FMOD_DSP*, int, int*, char*, int);
FC FMOD_DSP_GetParameterBool(FMOD_DSP*, int, FMOD_BOOL*, char*, int);
FC FMOD_DSP_GetType(FMOD_DSP*, FMOD_DSP_TYPE*);
FC FMOD_DSP_GetInfo(FMOD_DSP*, char*, unsigned int*, int*, int*, int*);
FC FMOD_DSP_SetMeteringEnabled(FMOD_DSP*, FMOD_BOOL, FMOD_BOOL);
FC FMOD_DSP_GetMeteringEnabled(FMOD_DSP*, FMOD_BOOL*, FMOD_BOOL*);
FC FMOD_DSP_SetChannelFormat(FMOD_DSP*, FMOD_CHANNELMASK, int, FMOD_SPEAKERMODE);
FC FMOD_DSP_GetMeteringInfo(FMOD_DSP*, FMOD_DSP_METERING_INFO*, FMOD_DSP_METERING_INFO*);

#define FMOD_CONTROL_DECL(K, H) \
FC FMOD_##K##_Stop(H*); \
FC FMOD_##K##_SetPaused(H*, FMOD_BOOL); \
FC FMOD_##K##_GetPaused(H*, FMOD_BOOL*); \
FC FMOD_##K##_SetVolume(H*, float); \
FC FMOD_##K##_GetVolume(H*, float*); \
FC FMOD_##K##_SetVolumeRamp(H*, FMOD_BOOL); \
FC FMOD_##K##_GetAudibility(H*, float*); \
FC FMOD_##K##_SetPitch(H*, float); \
FC FMOD_##K##_GetPitch(H*, float*); \
FC FMOD_##K##_SetMute(H*, FMOD_BOOL); \
FC FMOD_##K##_GetMute(H*, FMOD_BOOL*); \
FC FMOD_##K##_SetReverbProperties(H*, int, float); \
FC FMOD_##K##_SetMode(H*, FMOD_MODE); \
FC FMOD_##K##_GetMode(H*, FMOD_MODE*); \
FC FMOD_##K##_SetCallback(H*, FMOD_CHANNELCONTROL_CALLBACK); \
FC FMOD_##K##_IsPlaying(H*, FMOD_BOOL*); \
FC FMOD_##K##_SetPan(H*, float); \
FC FMOD_##K##_GetDSPClock(H*, unsigned long long*, unsigned long long*); \
FC FMOD_##K##_SetDelay(H*, unsigned long long, unsigned long long, FMOD_BOOL); \
FC FMOD_##K##_AddFadePoint(H*, unsigned long long, float); \
FC FMOD_##K##_GetDelay(H*, unsigned long long*, unsigned long long*, FMOD_BOOL*); \
FC FMOD_##K##_RemoveFadePoints(H*, unsigned long long, unsigned long long); \
FC FMOD_##K##_Set3DCustomRolloff(H*, FMOD_VECTOR*, int); \
FC FMOD_##K##_GetDSP(H*, int, FMOD_DSP**); \
FC FMOD_##K##_AddDSP(H*, int, FMOD_DSP*); \
FC FMOD_##K##_RemoveDSP(H*, FMOD_DSP*); \
FC FMOD_##K##_GetNumDSPs(H*, int*); \
FC FMOD_##K##_Set3DAttributes(H*, const FMOD_VECTOR*, const FMOD_VECTOR*); \
FC FMOD_##K##_Get3DAttributes(H*, FMOD_VECTOR*, FMOD_VECTOR*); \
FC FMOD_##K##_Set3DMinMaxDistance(H*, float, float); \
FC FMOD_##K##_Set3DLevel(H*, float); \
FC FMOD_##K##_SetUserData(H*, void*); \
FC FMOD_##K##_GetUserData(H*, void**);
FMOD_CONTROL_DECL(Channel, FMOD_CHANNEL)
FMOD_CONTROL_DECL(ChannelGroup, FMOD_CHANNELGROUP)

FC FMOD_Channel_SetFrequency(FMOD_CHANNEL*, float);
FC FMOD_Channel_GetFrequency(FMOD_CHANNEL*, float*);
FC FMOD_Channel_SetPriority(FMOD_CHANNEL*, int);
FC FMOD_Channel_SetPosition(FMOD_CHANNEL*, unsigned int, FMOD_TIMEUNIT);
FC FMOD_Channel_GetPosition(FMOD_CHANNEL*, unsigned int*, FMOD_TIMEUNIT);
FC FMOD_Channel_SetChannelGroup(FMOD_CHANNEL*, FMOD_CHANNELGROUP*);
FC FMOD_Channel_GetChannelGroup(FMOD_CHANNEL*, FMOD_CHANNELGROUP**);
FC FMOD_Channel_SetLoopCount(FMOD_CHANNEL*, int);
FC FMOD_Channel_SetLoopPoints(FMOD_CHANNEL*, unsigned int, FMOD_TIMEUNIT, unsigned int, FMOD_TIMEUNIT);
FC FMOD_Channel_IsVirtual(FMOD_CHANNEL*, FMOD_BOOL*);
FC FMOD_Channel_GetCurrentSound(FMOD_CHANNEL*, FMOD_SOUND**);

FC FMOD_ChannelGroup_Release(FMOD_CHANNELGROUP*);
FC FMOD_ChannelGroup_AddGroup(FMOD_CHANNELGROUP*, FMOD_CHANNELGROUP*, FMOD_BOOL, FMOD_DSPCONNECTION**);
FC FMOD_ChannelGroup_GetNumGroups(FMOD_CHANNELGROUP*, int*);
FC FMOD_ChannelGroup_GetGroup(FMOD_CHANNELGROUP*, int, FMOD_CHANNELGROUP**);
FC FMOD_ChannelGroup_GetName(FMOD_CHANNELGROUP*, char*, int);
FC FMOD_ChannelGroup_GetNumChannels(FMOD_CHANNELGROUP*, int*);
FC FMOD_ChannelGroup_GetChannel(FMOD_CHANNELGROUP*, int, FMOD_CHANNEL**);
#undef FC
#undef FMOD_CONTROL_DECL

namespace FMOD
{
	class DSP;
	class Sound;
	class Channel;
	class ChannelGroup;
	class System;
	class DSPConnection;

	// lit un booleen C (int) vers un bool C++
	template <class F> inline FMOD_RESULT boolOut(bool* out, F call)
	{
		FMOD_BOOL v = 0;
		FMOD_RESULT r = call(out ? &v : nullptr);
		if ( out ) { *out = v != 0; }
		return r;
	}

	class DSP
	{
		DSP();
		FMOD_DSP* h() { return reinterpret_cast<FMOD_DSP*>(this); }
	public:
		FMOD_RESULT release() { return FMOD_DSP_Release(h()); }
		FMOD_RESULT setActive(bool v) { return FMOD_DSP_SetActive(h(), v); }
		FMOD_RESULT getActive(bool* v) { return boolOut(v, [&](FMOD_BOOL* b) { return FMOD_DSP_GetActive(h(), b); }); }
		FMOD_RESULT setBypass(bool v) { return FMOD_DSP_SetBypass(h(), v); }
		FMOD_RESULT getBypass(bool* v) { return boolOut(v, [&](FMOD_BOOL* b) { return FMOD_DSP_GetBypass(h(), b); }); }
		FMOD_RESULT setWetDryMix(float a, float b, float c) { return FMOD_DSP_SetWetDryMix(h(), a, b, c); }
		FMOD_RESULT reset() { return FMOD_DSP_Reset(h()); }
		FMOD_RESULT setParameterFloat(int i, float v) { return FMOD_DSP_SetParameterFloat(h(), i, v); }
		FMOD_RESULT setParameterInt(int i, int v) { return FMOD_DSP_SetParameterInt(h(), i, v); }
		FMOD_RESULT setParameterBool(int i, bool v) { return FMOD_DSP_SetParameterBool(h(), i, v); }
		FMOD_RESULT getParameterFloat(int i, float* v, char* s, int n) { return FMOD_DSP_GetParameterFloat(h(), i, v, s, n); }
		FMOD_RESULT getParameterInt(int i, int* v, char* s, int n) { return FMOD_DSP_GetParameterInt(h(), i, v, s, n); }
		FMOD_RESULT getParameterBool(int i, bool* v, char* s, int n) { return boolOut(v, [&](FMOD_BOOL* b) { return FMOD_DSP_GetParameterBool(h(), i, b, s, n); }); }
		FMOD_RESULT getType(FMOD_DSP_TYPE* t) { return FMOD_DSP_GetType(h(), t); }
		FMOD_RESULT getInfo(char* name, unsigned int* ver, int* ch, int* w, int* he) { return FMOD_DSP_GetInfo(h(), name, ver, ch, w, he); }
		FMOD_RESULT setMeteringEnabled(bool in, bool out) { return FMOD_DSP_SetMeteringEnabled(h(), in, out); }
		FMOD_RESULT setChannelFormat(FMOD_CHANNELMASK m, int n, FMOD_SPEAKERMODE s) { return FMOD_DSP_SetChannelFormat(h(), m, n, s); }
		FMOD_RESULT getMeteringEnabled(bool* in, bool* out)
		{
			FMOD_BOOL a = 0, b = 0;
			FMOD_RESULT r = FMOD_DSP_GetMeteringEnabled(h(), in ? &a : nullptr, out ? &b : nullptr);
			if ( in ) { *in = a != 0; }
			if ( out ) { *out = b != 0; }
			return r;
		}
		FMOD_RESULT getMeteringInfo(FMOD_DSP_METERING_INFO* in, FMOD_DSP_METERING_INFO* out) { return FMOD_DSP_GetMeteringInfo(h(), in, out); }
	};

	class Sound
	{
		Sound();
		FMOD_SOUND* h() { return reinterpret_cast<FMOD_SOUND*>(this); }
	public:
		FMOD_RESULT release() { return FMOD_Sound_Release(h()); }
		FMOD_RESULT lock(unsigned int o, unsigned int l, void** p1, void** p2, unsigned int* l1, unsigned int* l2) { return FMOD_Sound_Lock(h(), o, l, p1, p2, l1, l2); }
		FMOD_RESULT unlock(void* p1, void* p2, unsigned int l1, unsigned int l2) { return FMOD_Sound_Unlock(h(), p1, p2, l1, l2); }
		FMOD_RESULT set3DMinMaxDistance(float a, float b) { return FMOD_Sound_Set3DMinMaxDistance(h(), a, b); }
		FMOD_RESULT getName(char* n, int l) { return FMOD_Sound_GetName(h(), n, l); }
		FMOD_RESULT getLength(unsigned int* l, FMOD_TIMEUNIT t) { return FMOD_Sound_GetLength(h(), l, t); }
		FMOD_RESULT getOpenState(FMOD_OPENSTATE* s, unsigned int* pct, bool* starving, bool* disk)
		{
			FMOD_BOOL a = 0, b = 0;
			FMOD_RESULT r = FMOD_Sound_GetOpenState(h(), s, pct, starving ? &a : nullptr, disk ? &b : nullptr);
			if ( starving ) { *starving = a != 0; }
			if ( disk ) { *disk = b != 0; }
			return r;
		}
		FMOD_RESULT getNumSyncPoints(int* n) { return FMOD_Sound_GetNumSyncPoints(h(), n); }
		FMOD_RESULT getSyncPoint(int i, FMOD_SYNCPOINT** p) { return FMOD_Sound_GetSyncPoint(h(), i, p); }
		FMOD_RESULT getSyncPointInfo(FMOD_SYNCPOINT* p, char* n, int l, unsigned int* o, FMOD_TIMEUNIT t) { return FMOD_Sound_GetSyncPointInfo(h(), p, n, l, o, t); }
		FMOD_RESULT addSyncPoint(unsigned int o, FMOD_TIMEUNIT t, const char* n, FMOD_SYNCPOINT** p) { return FMOD_Sound_AddSyncPoint(h(), o, t, n, p); }
		FMOD_RESULT deleteSyncPoint(FMOD_SYNCPOINT* p) { return FMOD_Sound_DeleteSyncPoint(h(), p); }
		FMOD_RESULT setMode(FMOD_MODE m) { return FMOD_Sound_SetMode(h(), m); }
		FMOD_RESULT setLoopCount(int n) { return FMOD_Sound_SetLoopCount(h(), n); }
		FMOD_RESULT getFormat(FMOD_SOUND_TYPE* t, FMOD_SOUND_FORMAT* f, int* c, int* b) { return FMOD_Sound_GetFormat(h(), t, f, c, b); }
		FMOD_RESULT getDefaults(float* f, int* p) { return FMOD_Sound_GetDefaults(h(), f, p); }
		FMOD_RESULT getUserData(void** p) { return FMOD_Sound_GetUserData(h(), p); }
		FMOD_RESULT setUserData(void* p) { return FMOD_Sound_SetUserData(h(), p); }
	};

	class ChannelControl {};

#define FMOD_CONTROL_METHODS(K) \
		FMOD_RESULT stop() { return FMOD_##K##_Stop(h()); } \
		FMOD_RESULT setPaused(bool v) { return FMOD_##K##_SetPaused(h(), v); } \
		FMOD_RESULT getPaused(bool* v) { return boolOut(v, [&](FMOD_BOOL* b) { return FMOD_##K##_GetPaused(h(), b); }); } \
		FMOD_RESULT setVolume(float v) { return FMOD_##K##_SetVolume(h(), v); } \
		FMOD_RESULT getVolume(float* v) { return FMOD_##K##_GetVolume(h(), v); } \
		FMOD_RESULT setVolumeRamp(bool v) { return FMOD_##K##_SetVolumeRamp(h(), v); } \
		FMOD_RESULT getAudibility(float* v) { return FMOD_##K##_GetAudibility(h(), v); } \
		FMOD_RESULT setPitch(float v) { return FMOD_##K##_SetPitch(h(), v); } \
		FMOD_RESULT getPitch(float* v) { return FMOD_##K##_GetPitch(h(), v); } \
		FMOD_RESULT setMute(bool v) { return FMOD_##K##_SetMute(h(), v); } \
		FMOD_RESULT getMute(bool* v) { return boolOut(v, [&](FMOD_BOOL* b) { return FMOD_##K##_GetMute(h(), b); }); } \
		FMOD_RESULT setReverbProperties(int i, float w) { return FMOD_##K##_SetReverbProperties(h(), i, w); } \
		FMOD_RESULT setMode(FMOD_MODE m) { return FMOD_##K##_SetMode(h(), m); } \
		FMOD_RESULT getMode(FMOD_MODE* m) { return FMOD_##K##_GetMode(h(), m); } \
		FMOD_RESULT setCallback(FMOD_CHANNELCONTROL_CALLBACK c) { return FMOD_##K##_SetCallback(h(), c); } \
		FMOD_RESULT isPlaying(bool* v) { return boolOut(v, [&](FMOD_BOOL* b) { return FMOD_##K##_IsPlaying(h(), b); }); } \
		FMOD_RESULT setPan(float v) { return FMOD_##K##_SetPan(h(), v); } \
		FMOD_RESULT getDSPClock(unsigned long long* a, unsigned long long* b) { return FMOD_##K##_GetDSPClock(h(), a, b); } \
		FMOD_RESULT setDelay(unsigned long long a, unsigned long long b, bool s = true) { return FMOD_##K##_SetDelay(h(), a, b, s); } \
		FMOD_RESULT addFadePoint(unsigned long long c, float v) { return FMOD_##K##_AddFadePoint(h(), c, v); } \
		FMOD_RESULT getDelay(unsigned long long* a, unsigned long long* b, bool* s = nullptr) { return boolOut(s, [&](FMOD_BOOL* f) { return FMOD_##K##_GetDelay(h(), a, b, f); }); } \
		FMOD_RESULT removeFadePoints(unsigned long long a, unsigned long long b) { return FMOD_##K##_RemoveFadePoints(h(), a, b); } \
		FMOD_RESULT set3DCustomRolloff(FMOD_VECTOR* p, int n) { return FMOD_##K##_Set3DCustomRolloff(h(), p, n); } \
		FMOD_RESULT getDSP(int i, DSP** d) { return FMOD_##K##_GetDSP(h(), i, reinterpret_cast<FMOD_DSP**>(d)); } \
		FMOD_RESULT addDSP(int i, DSP* d) { return FMOD_##K##_AddDSP(h(), i, reinterpret_cast<FMOD_DSP*>(d)); } \
		FMOD_RESULT removeDSP(DSP* d) { return FMOD_##K##_RemoveDSP(h(), reinterpret_cast<FMOD_DSP*>(d)); } \
		FMOD_RESULT getNumDSPs(int* n) { return FMOD_##K##_GetNumDSPs(h(), n); } \
		FMOD_RESULT set3DAttributes(const FMOD_VECTOR* p, const FMOD_VECTOR* v) { return FMOD_##K##_Set3DAttributes(h(), p, v); } \
		FMOD_RESULT get3DAttributes(FMOD_VECTOR* p, FMOD_VECTOR* v) { return FMOD_##K##_Get3DAttributes(h(), p, v); } \
		FMOD_RESULT set3DMinMaxDistance(float a, float b) { return FMOD_##K##_Set3DMinMaxDistance(h(), a, b); } \
		FMOD_RESULT set3DLevel(float v) { return FMOD_##K##_Set3DLevel(h(), v); } \
		FMOD_RESULT setUserData(void* p) { return FMOD_##K##_SetUserData(h(), p); } \
		FMOD_RESULT getUserData(void** p) { return FMOD_##K##_GetUserData(h(), p); }

	class Channel : public ChannelControl
	{
		Channel();
		FMOD_CHANNEL* h() { return reinterpret_cast<FMOD_CHANNEL*>(this); }
	public:
		FMOD_CONTROL_METHODS(Channel)
		FMOD_RESULT setFrequency(float f) { return FMOD_Channel_SetFrequency(h(), f); }
		FMOD_RESULT getFrequency(float* f) { return FMOD_Channel_GetFrequency(h(), f); }
		FMOD_RESULT setPriority(int p) { return FMOD_Channel_SetPriority(h(), p); }
		FMOD_RESULT setPosition(unsigned int p, FMOD_TIMEUNIT t) { return FMOD_Channel_SetPosition(h(), p, t); }
		FMOD_RESULT getPosition(unsigned int* p, FMOD_TIMEUNIT t) { return FMOD_Channel_GetPosition(h(), p, t); }
		FMOD_RESULT setChannelGroup(ChannelGroup* g) { return FMOD_Channel_SetChannelGroup(h(), reinterpret_cast<FMOD_CHANNELGROUP*>(g)); }
		FMOD_RESULT getChannelGroup(ChannelGroup** g) { return FMOD_Channel_GetChannelGroup(h(), reinterpret_cast<FMOD_CHANNELGROUP**>(g)); }
		FMOD_RESULT setLoopCount(int n) { return FMOD_Channel_SetLoopCount(h(), n); }
		FMOD_RESULT setLoopPoints(unsigned int a, FMOD_TIMEUNIT at, unsigned int b, FMOD_TIMEUNIT bt) { return FMOD_Channel_SetLoopPoints(h(), a, at, b, bt); }
		FMOD_RESULT isVirtual(bool* v) { return boolOut(v, [&](FMOD_BOOL* b) { return FMOD_Channel_IsVirtual(h(), b); }); }
		FMOD_RESULT getCurrentSound(Sound** s) { return FMOD_Channel_GetCurrentSound(h(), reinterpret_cast<FMOD_SOUND**>(s)); }
	};

	class ChannelGroup : public ChannelControl
	{
		ChannelGroup();
		FMOD_CHANNELGROUP* h() { return reinterpret_cast<FMOD_CHANNELGROUP*>(this); }
	public:
		FMOD_CONTROL_METHODS(ChannelGroup)
		FMOD_RESULT release() { return FMOD_ChannelGroup_Release(h()); }
		FMOD_RESULT addGroup(ChannelGroup* g, bool propagate = true, DSPConnection** c = nullptr)
		{
			return FMOD_ChannelGroup_AddGroup(h(), reinterpret_cast<FMOD_CHANNELGROUP*>(g), propagate, reinterpret_cast<FMOD_DSPCONNECTION**>(c));
		}
		FMOD_RESULT getNumGroups(int* n) { return FMOD_ChannelGroup_GetNumGroups(h(), n); }
		FMOD_RESULT getGroup(int i, ChannelGroup** g) { return FMOD_ChannelGroup_GetGroup(h(), i, reinterpret_cast<FMOD_CHANNELGROUP**>(g)); }
		FMOD_RESULT getName(char* n, int l) { return FMOD_ChannelGroup_GetName(h(), n, l); }
		FMOD_RESULT getNumChannels(int* n) { return FMOD_ChannelGroup_GetNumChannels(h(), n); }
		FMOD_RESULT getChannel(int i, Channel** c) { return FMOD_ChannelGroup_GetChannel(h(), i, reinterpret_cast<FMOD_CHANNEL**>(c)); }
	};
#undef FMOD_CONTROL_METHODS

	class System
	{
		System();
		FMOD_SYSTEM* h() { return reinterpret_cast<FMOD_SYSTEM*>(this); }
	public:
		FMOD_RESULT release() { return FMOD_System_Release(h()); }
		FMOD_RESULT init(int n, FMOD_INITFLAGS f, void* d) { return FMOD_System_Init(h(), n, f, d); }
		FMOD_RESULT close() { return FMOD_System_Close(h()); }
		FMOD_RESULT update() { return FMOD_System_Update(h()); }
		FMOD_RESULT getVersion(unsigned int* v) { return FMOD_System_GetVersion(h(), v); }
		FMOD_RESULT createSound(const char* n, FMOD_MODE m, FMOD_CREATESOUNDEXINFO* e, Sound** s) { return FMOD_System_CreateSound(h(), n, m, e, reinterpret_cast<FMOD_SOUND**>(s)); }
		FMOD_RESULT createStream(const char* n, FMOD_MODE m, FMOD_CREATESOUNDEXINFO* e, Sound** s) { return FMOD_System_CreateStream(h(), n, m, e, reinterpret_cast<FMOD_SOUND**>(s)); }
		FMOD_RESULT createDSPByType(FMOD_DSP_TYPE t, DSP** d) { return FMOD_System_CreateDSPByType(h(), t, reinterpret_cast<FMOD_DSP**>(d)); }
		FMOD_RESULT createChannelGroup(const char* n, ChannelGroup** g) { return FMOD_System_CreateChannelGroup(h(), n, reinterpret_cast<FMOD_CHANNELGROUP**>(g)); }
		FMOD_RESULT getMasterChannelGroup(ChannelGroup** g) { return FMOD_System_GetMasterChannelGroup(h(), reinterpret_cast<FMOD_CHANNELGROUP**>(g)); }
		FMOD_RESULT playSound(Sound* s, ChannelGroup* g, bool p, Channel** c)
		{
			return FMOD_System_PlaySound(h(), reinterpret_cast<FMOD_SOUND*>(s), reinterpret_cast<FMOD_CHANNELGROUP*>(g), p, reinterpret_cast<FMOD_CHANNEL**>(c));
		}
		FMOD_RESULT getNumDrivers(int* n) { return FMOD_System_GetNumDrivers(h(), n); }
		FMOD_RESULT getDriverInfo(int i, char* n, int l, FMOD_GUID* g, int* r, FMOD_SPEAKERMODE* m, int* c) { return FMOD_System_GetDriverInfo(h(), i, n, l, g, r, m, c); }
		FMOD_RESULT setDriver(int d) { return FMOD_System_SetDriver(h(), d); }
		FMOD_RESULT getDriver(int* d) { return FMOD_System_GetDriver(h(), d); }
		FMOD_RESULT setSoftwareChannels(int n) { return FMOD_System_SetSoftwareChannels(h(), n); }
		FMOD_RESULT setSoftwareFormat(int r, FMOD_SPEAKERMODE m, int n) { return FMOD_System_SetSoftwareFormat(h(), r, m, n); }
		FMOD_RESULT getSoftwareFormat(int* r, FMOD_SPEAKERMODE* m, int* n) { return FMOD_System_GetSoftwareFormat(h(), r, m, n); }
		FMOD_RESULT setDSPBufferSize(unsigned int l, int n) { return FMOD_System_SetDSPBufferSize(h(), l, n); }
		FMOD_RESULT getDSPBufferSize(unsigned int* l, int* n) { return FMOD_System_GetDSPBufferSize(h(), l, n); }
		FMOD_RESULT setAdvancedSettings(FMOD_ADVANCEDSETTINGS* s) { return FMOD_System_SetAdvancedSettings(h(), s); }
		FMOD_RESULT getAdvancedSettings(FMOD_ADVANCEDSETTINGS* s) { return FMOD_System_GetAdvancedSettings(h(), s); }
		FMOD_RESULT set3DSettings(float a, float b, float c) { return FMOD_System_Set3DSettings(h(), a, b, c); }
		FMOD_RESULT set3DNumListeners(int n) { return FMOD_System_Set3DNumListeners(h(), n); }
		FMOD_RESULT set3DListenerAttributes(int i, const FMOD_VECTOR* p, const FMOD_VECTOR* v, const FMOD_VECTOR* f, const FMOD_VECTOR* u) { return FMOD_System_Set3DListenerAttributes(h(), i, p, v, f, u); }
		FMOD_RESULT get3DListenerAttributes(int i, FMOD_VECTOR* p, FMOD_VECTOR* v, FMOD_VECTOR* f, FMOD_VECTOR* u) { return FMOD_System_Get3DListenerAttributes(h(), i, p, v, f, u); }
		FMOD_RESULT setReverbProperties(int i, const FMOD_REVERB_PROPERTIES* p) { return FMOD_System_SetReverbProperties(h(), i, p); }
		FMOD_RESULT getChannelsPlaying(int* a, int* b = nullptr) { return FMOD_System_GetChannelsPlaying(h(), a, b); }
		FMOD_RESULT getRecordNumDrivers(int* a, int* b) { return FMOD_System_GetRecordNumDrivers(h(), a, b); }
		FMOD_RESULT getRecordDriverInfo(int i, char* n, int l, FMOD_GUID* g, int* r, FMOD_SPEAKERMODE* m, int* c, FMOD_DRIVER_STATE* s) { return FMOD_System_GetRecordDriverInfo(h(), i, n, l, g, r, m, c, s); }
		FMOD_RESULT getRecordPosition(int i, unsigned int* p) { return FMOD_System_GetRecordPosition(h(), i, p); }
		FMOD_RESULT recordStart(int i, Sound* s, bool l) { return FMOD_System_RecordStart(h(), i, reinterpret_cast<FMOD_SOUND*>(s), l); }
		FMOD_RESULT recordStop(int i) { return FMOD_System_RecordStop(h(), i); }
		FMOD_RESULT isRecording(int i, bool* v) { return boolOut(v, [&](FMOD_BOOL* b) { return FMOD_System_IsRecording(h(), i, b); }); }
	};

	inline FMOD_RESULT System_Create(System** s, unsigned int version = FMOD_VERSION)
	{
		return FMOD_System_Create(reinterpret_cast<FMOD_SYSTEM**>(s), version);
	}
}
