import random
import discord
from discord.ext import commands
import yt_dlp
import asyncio
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import os

YDL_OPTIONS = {
    'format': 'bestaudio/best',
    'quiet': True,
    'no_warnings': True,
    'default_search': 'ytsearch',
    'extract_flat': 'in_playlist'
}

FFMPEG_OPTIONS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn"
}

class Music(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.queues = {}
        self.current = {}
        self.last_messages = {}

    async def search_youtube(self, query):
        loop = asyncio.get_event_loop()
        def extract():
            with yt_dlp.YoutubeDL(YDL_OPTIONS) as ydl:
                info = ydl.extract_info(query, download=False)
                return info
        return await loop.run_in_executor(None, extract)
    
    async def get_audio(self, query):
        with yt_dlp.YoutubeDL({'format': 'bestaudio/best', 'quiet': True}) as ydl:
            info = await asyncio.get_event_loop().run_in_executor(
                None, lambda: ydl.extract_info(query, download=False)
            )
            return info.get('url', query)

    async def play_next(self, ctx):
        guild_id = ctx.guild.id
        
        if guild_id in self.last_messages:
            try:
                await self.last_messages[guild_id].delete()
            except discord.NotFound:
                pass
            except Exception as e:
                print(f"Error deleting message: {e}")

        if guild_id not in self.queues or len(self.queues[guild_id]) == 0:
            embed = discord.Embed(
                description="No more songs in the queue",
                color=discord.Color.from_rgb(43, 45, 49)
            )
            await ctx.send(embed=embed)
            return
        
        song_info = self.queues[guild_id].pop(0)
        self.current[guild_id] = song_info

        try:
            url = song_info['url']
            if "youtube.com" in url or "youtu.be" in url:
                with yt_dlp.YoutubeDL({'format': 'bestaudio/best', 'quiet': True}) as ydl:
                    info = await asyncio.get_event_loop().run_in_executor(
                        None, lambda: ydl.extract_info(url, download=False)
                    )
                    url = info['url']
        except Exception as e:
            print(f"Error extracting streaming URL: {e}")
            embed = discord.Embed(
                description=f"Cannot play :c : **{song_info['title']}**",
                color=discord.Color.from_rgb(43, 45, 49)
            )
            await ctx.send(embed=embed)
            await self.play_next(ctx)
            return

        source = discord.FFmpegPCMAudio(url, **FFMPEG_OPTIONS)
        voice = ctx.voice_client
        
        def after_playing(error):
            if error:
                print(error)
            future = asyncio.run_coroutine_threadsafe(self.play_next(ctx), self.bot.loop)
            try:
                future.result()
            except:
                pass

        voice.play(source, after=after_playing)
        
        embed = discord.Embed(
            description=f"Tocando **[{song_info['title']}]({song_info['url']})**",
            color=discord.Color.from_rgb(43, 45, 49)
        )
        msg = await ctx.send(embed=embed)
        self.last_messages[guild_id] = msg
    
    @commands.command()
    async def ping(self, ctx):
        await ctx.send("Pong!")

    @commands.command()
    async def join(self, ctx):
        try:
            if not ctx.author.voice:
                embed = discord.Embed(description="You are not in a voice channel.", color=discord.Color.from_rgb(43, 45, 49))
                await ctx.send(embed=embed)
                return
            channel = ctx.author.voice.channel
            if ctx.voice_client is None:
                await channel.connect()
        except Exception as e:
            embed = discord.Embed(description=f"Error joining voice channel: {str(e)}", color=discord.Color.from_rgb(43, 45, 49))
            await ctx.send(embed=embed)
            print(e)

    @commands.command()
    async def leave(self, ctx):
        try:
            if ctx.voice_client:
                await ctx.voice_client.disconnect()
        except Exception as e:
            embed = discord.Embed(description=f"Error leaving voice channel: {str(e)}", color=discord.Color.from_rgb(43, 45, 49))
            await ctx.send(embed=embed)
            print(e)

    @commands.command()
    async def play(self, ctx, *, query):
        if not ctx.author.voice:
            embed = discord.Embed(description="You are not in a voice channel.", color=discord.Color.from_rgb(43, 45, 49))
            await ctx.send(embed=embed)
            return
        
        voice = ctx.voice_client
        if voice is None:
            voice = await ctx.author.voice.channel.connect()

        embed = discord.Embed(description="Searching...", color=discord.Color.from_rgb(43, 45, 49))
        status_msg = await ctx.send(embed=embed)
        
        data = await self.search_youtube(query)
        guild_id = ctx.guild.id
        
        if guild_id not in self.queues:
            self.queues[guild_id] = []

        if data and 'entries' in data and data.get('_type') == 'playlist':
            songs_added = 0
            for entry in data['entries']:
                if entry:
                    url_song = entry.get('url') or f"https://www.youtube.com/watch?v={entry.get('id')}"
                    self.queues[guild_id].append({
                        "title": entry.get('title', 'Playlist Track'),
                        "url": url_song
                    })
                    songs_added += 1
            
            try:
                await status_msg.delete()
            except discord.NotFound:
                pass

            embed = discord.Embed(
                description=f"Adding **{songs_added}** songs.",
                color=discord.Color.from_rgb(43, 45, 49)
            )
            await ctx.send(embed=embed)
        
        else:
            if data and 'entries' in data:
                data = data['entries'][0]
            
            if not data:
                try:
                    await status_msg.delete()
                except discord.NotFound:
                    pass
                embed = discord.Embed(description="No songs found.", color=discord.Color.from_rgb(43, 45, 49))
                await ctx.send(embed=embed)
                return

            song = {
                "title": data['title'],
                "url": data.get('url') or f"https://www.youtube.com/watch?v={data.get('id')}"
            }
            self.queues[guild_id].append(song)
            
            try:
                await status_msg.delete()
            except discord.NotFound:
                pass

            embed = discord.Embed(
                description=f"Added to your queue: **[{song['title']}]({song['url']})**",
                color=discord.Color.from_rgb(43, 45, 49)
            )
            await ctx.send(embed=embed)

        if not voice.is_playing() and not voice.is_paused():
            await self.play_next(ctx)

    @commands.command()
    async def pause(self, ctx):
        voice = ctx.voice_client
        if voice and voice.is_playing():
            voice.pause()
            embed = discord.Embed(description="Paused.", color=discord.Color.from_rgb(43, 45, 49))
            await ctx.send(embed=embed)

    @commands.command()
    async def resume(self, ctx):
        voice = ctx.voice_client
        if voice and voice.is_paused():
            voice.resume()
            embed = discord.Embed(description="Resumed.", color=discord.Color.from_rgb(43, 45, 49))
            await ctx.send(embed=embed)

    @commands.command()
    async def stop(self, ctx):
        guild_id = ctx.guild.id
        if guild_id in self.queues:
            self.queues[guild_id] = []
        voice = ctx.voice_client
        if voice:
            voice.stop()
        embed = discord.Embed(description="Stopped.", color=discord.Color.from_rgb(43, 45, 49))
        await ctx.send(embed=embed)

    @commands.command()
    async def queue(self, ctx):
        guild_id = ctx.guild.id
        if guild_id not in self.queues or len(self.queues[guild_id]) == 0:
            embed = discord.Embed(description="Your queue is empty.", color=discord.Color.from_rgb(43, 45, 49))
            await ctx.send(embed=embed)
            return
        
        message = ""
        for i, song in enumerate(self.queues[guild_id][:10], start=1):
            message += f"{i}. [{song['title']}]({song['url']})\n"
        
        total_songs = len(self.queues[guild_id])
        if total_songs > 10:
            message += f"... and {total_songs - 10} more songs."
            
        embed = discord.Embed(
            title="Song Queue",
            description=message,
            color=discord.Color.from_rgb(43, 45, 49)
        )
        await ctx.send(embed=embed)

    @commands.command()
    async def shuffle(self, ctx):
        guild_id = ctx.guild.id 
        if guild_id not in self.queues:
            embed = discord.Embed(description="No songs to shuffle.", color=discord.Color.from_rgb(43, 45, 49))
            await ctx.send(embed=embed)
            return
        if len(self.queues[guild_id]) < 2:
            embed = discord.Embed(description="Not enough songs to shuffle.", color=discord.Color.from_rgb(43, 45, 49))
            await ctx.send(embed=embed)
            return
        random.shuffle(self.queues[guild_id])
        embed = discord.Embed(description="Shuffled the queue.", color=discord.Color.from_rgb(43, 45, 49))
        await ctx.send(embed=embed)

    @commands.command()
    async def clear(self, ctx):
        guild_id = ctx.guild.id
        
        if guild_id not in self.queues or len(self.queues[guild_id]) == 0:
            embed = discord.Embed(description="Your queue is empty.", color=discord.Color.from_rgb(43, 45, 49))
            await ctx.send(embed=embed)
            return

        embed = discord.Embed(
            description="Are you sure you want to clear your queue? (Yes or no?)",
            color=discord.Color.from_rgb(43, 45, 49)
        )
        await ctx.send(embed=embed)

        affirmations = ["yes", "y", "si", "simon", "simón", "sisa"]
        negations = ["no", "nosa", "nel", "nou"]

        def check(m):
            return m.author == ctx.author and m.channel == ctx.channel

        try:
            response = await self.bot.wait_for('message', check=check, timeout=30.0)
            contenido = response.content.strip().lower()

            if contenido in affirmations:
                self.queues[guild_id] = []
                embed = discord.Embed(description="Your queue has been cleared.", color=discord.Color.from_rgb(43, 45, 49))
                await ctx.send(embed=embed)
            
            elif contenido in negations:
                embed = discord.Embed(description="Okay, I won't clear your queue.", color=discord.Color.from_rgb(43, 45, 49))
                await ctx.send(embed=embed)
            
            else:
                embed = discord.Embed(description="Please respond with 'yes' or 'no'.", color=discord.Color.from_rgb(43, 45, 49))
                await ctx.send(embed=embed)

        except asyncio.TimeoutError:
            embed = discord.Embed(description="You took too long to respond.", color=discord.Color.from_rgb(43, 45, 49))
            await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(Music(bot))