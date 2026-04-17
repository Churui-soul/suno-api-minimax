import axios, { AxiosInstance } from 'axios';
import pino from 'pino';

const logger = pino();
export const DEFAULT_MODEL = 'music-2.6';
export const MINIMAX_BASE_URL = 'https://api.minimaxi.com';

export interface AudioInfo {
  id: string;
  title?: string;
  image_url?: string;
  lyric?: string;
  audio_url?: string;
  video_url?: string;
  created_at: string;
  model_name: string;
  gpt_description_prompt?: string;
  prompt?: string;
  status: string;
  type?: string;
  tags?: string;
  negative_tags?: string;
  duration?: string;
  error_message?: string;
}

export interface LyricsResult {
  song_title: string;
  style_tags: string;
  lyrics: string;
  base_resp: {
    status_code: number;
    status_msg: string;
  };
}

export interface MusicGenerationResult {
  data: {
    status: number;
    audio: string;
  };
  trace_id: string;
  extra_info?: {
    music_duration?: number;
    music_sample_rate?: number;
    music_channel?: number;
    bitrate?: number;
    music_size?: number;
  };
  analysis_info: any;
  base_resp: {
    status_code: number;
    status_msg: string;
  };
}

class MiniMaxApi {
  private readonly client: AxiosInstance;
  private apiKey: string;

  constructor(apiKey: string) {
    this.apiKey = apiKey;
    this.client = axios.create({
      baseURL: MINIMAX_BASE_URL,
      headers: {
        'Authorization': `Bearer ${this.apiKey}`,
        'Content-Type': 'application/json'
      }
    });
  }

  /**
   * Generate lyrics based on a prompt
   * @param prompt The prompt/description for the song
   * @param mode Generation mode: 'write_full_song' or 'edit'
   * @param title Optional title for the song
   * @param existingLyrics Existing lyrics for edit mode
   */
  public async generateLyrics(
    prompt: string,
    mode: 'write_full_song' | 'edit' = 'write_full_song',
    title?: string,
    existingLyrics?: string
  ): Promise<LyricsResult> {
    logger.info('Generating lyrics with prompt:', prompt);

    const payload: any = {
      mode: mode,
      prompt: prompt || ''
    };

    if (title) {
      payload.title = title;
    }

    if (mode === 'edit' && existingLyrics) {
      payload.lyrics = existingLyrics;
    }

    const response = await this.client.post('/v1/lyrics_generation', payload);
    return response.data;
  }

  /**
   * Generate music from lyrics and prompt
   * @param model Model to use: 'music-2.6', 'music-2.6-free', 'music-cover', 'music-cover-free'
   * @param prompt Music description/prompt
   * @param lyrics Song lyrics (optional for instrumental)
   * @param isInstrumental Whether to generate instrumental music
   * @param outputFormat Output format: 'url' or 'hex'
   * @param stream Whether to use streaming
   */
  public async generateMusic(
    model: string = DEFAULT_MODEL,
    prompt: string,
    lyrics?: string,
    isInstrumental: boolean = false,
    outputFormat: 'url' | 'hex' = 'url',
    stream: boolean = false
  ): Promise<MusicGenerationResult> {
    logger.info('Generating music with prompt:', prompt);

    const payload: any = {
      model: model,
      prompt: prompt,
      stream: stream,
      output_format: outputFormat,
      is_instrumental: isInstrumental
    };

    if (lyrics && !isInstrumental) {
      payload.lyrics = lyrics;
    }

    const response = await this.client.post('/v1/music_generation', payload);
    return response.data;
  }

  /**
   * Generate music with full parameters
   */
  public async custom_generate(
    prompt: string,
    tags: string,
    title: string,
    make_instrumental: boolean = false,
    model?: string,
    wait_audio: boolean = false,
    negative_tags?: string,
    lyrics?: string
  ): Promise<AudioInfo[]> {
    const musicResult = await this.generateMusic(
      model || DEFAULT_MODEL,
      prompt,
      lyrics,
      make_instrumental,
      'url',
      false
    );

    const audioInfo: AudioInfo = {
      id: musicResult.trace_id,
      title: title || 'Generated Song',
      audio_url: musicResult.data.status === 2 ? `data:audio/mp3;base64,${musicResult.data.audio}` : undefined,
      status: musicResult.data.status === 2 ? 'streaming' : 'pending',
      model_name: model || DEFAULT_MODEL,
      tags: tags,
      lyric: lyrics,
      created_at: new Date().toISOString(),
      prompt: prompt,
      duration: musicResult.extra_info?.music_duration?.toString()
    };

    return [audioInfo];
  }

  /**
   * Generate music from a simple prompt (OpenAI-compatible format for /v1/chat/completions)
   */
  public async generate(
    prompt: string,
    make_instrumental: boolean = false,
    model?: string,
    wait_audio: boolean = false
  ): Promise<AudioInfo[]> {
    return this.custom_generate(
      prompt,
      '',
      'Generated Song',
      make_instrumental,
      model || DEFAULT_MODEL,
      wait_audio
    );
  }

  /**
   * Get account quota/limit information
   */
  public async get_credits(): Promise<object> {
    // MiniMax doesn't have a direct quota API, return estimated info
    // In production, you might want to track usage locally or use a different approach
    return {
      credits_left: 'unlimited',
      period: 'N/A',
      monthly_limit: 'unlimited',
      monthly_usage: 0,
      message: 'MiniMax API - check your account at platform.minimaxi.com'
    };
  }

  /**
   * Get music information (stub for compatibility)
   */
  public async get(songIds?: string[], page?: string | null): Promise<AudioInfo[]> {
    // MiniMax music generation is synchronous, no polling needed
    // Return empty array as the music is already generated
    return [];
  }

  /**
   * Concatenate clips (not applicable for MiniMax)
   */
  public async concatenate(clip_id: string): Promise<AudioInfo> {
    throw new Error('Concatenate is not supported in MiniMax API');
  }

  /**
   * Extend audio (not applicable for MiniMax)
   */
  public async extendAudio(
    audioId: string,
    prompt: string = '',
    continueAt: number = 0,
    tags: string = '',
    negative_tags: string = '',
    title: string = '',
    model?: string,
    wait_audio?: boolean
  ): Promise<AudioInfo[]> {
    throw new Error('Extend audio is not supported in MiniMax API');
  }

  /**
   * Generate stems (not applicable for MiniMax)
   */
  public async generateStems(song_id: string): Promise<AudioInfo[]> {
    throw new Error('Generate stems is not supported in MiniMax API');
  }

  /**
   * Get lyric alignment (not applicable for MiniMax)
   */
  public async getLyricAlignment(song_id: string): Promise<object> {
    throw new Error('Get lyric alignment is not supported in MiniMax API');
  }

  /**
   * Get clip info (not applicable for MiniMax)
   */
  public async getClip(clipId: string): Promise<object> {
    throw new Error('Get clip is not supported in MiniMax API');
  }

  /**
   * Get persona paginated (not applicable for MiniMax)
   */
  public async getPersonaPaginated(personaId: string, page: number = 1): Promise<object> {
    throw new Error('Get persona is not supported in MiniMax API');
  }
}

// Factory function with caching
const globalForMiniMaxApi = global as unknown as { miniMaxApiCache?: Map<string, MiniMaxApi> };
const cache = globalForMiniMaxApi.miniMaxApiCache || new Map<string, MiniMaxApi>();
globalForMiniMaxApi.miniMaxApiCache = cache;

export const miniMaxApi = async (apiKey?: string) => {
  const resolvedKey = apiKey || process.env.MINIMAX_API_KEY;
  if (!resolvedKey) {
    throw new Error('MiniMax API key is required. Please set MINIMAX_API_KEY environment variable.');
  }

  // Check if the instance for this API key already exists in the cache
  const cachedInstance = cache.get(resolvedKey);
  if (cachedInstance) {
    return cachedInstance;
  }

  // If not, create a new instance
  const instance = new MiniMaxApi(resolvedKey);
  cache.set(resolvedKey, instance);

  return instance;
};
