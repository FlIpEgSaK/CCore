/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ft_split.c                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: fida-sil <marvin@42.fr>                    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2025/11/04 14:11:26 by fida-sil          #+#    #+#             */
/*   Updated: 2025/11/06 12:30:26 by fida-sil         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "libft.h"

static char			*word_set(const char *start, size_t len);
static size_t		word_count(const char *s, char c);
static void			ft_free(char **arr);
static char			**fill_words(char **arr, const char *s, char c, size_t w);

char	**ft_split(char const *s, char c)
{
	size_t	words;
	char	**arr;

	if (!s)
		return (NULL);
	words = word_count(s, c);
	arr = (char **)malloc((words + 1) * sizeof(char *));
	if (!arr)
		return (NULL);
	return (fill_words(arr, s, c, words));
}

static char	**fill_words(char **arr, const char *s, char c, size_t w)
{
	size_t		i;
	const char	*p;
	const char	*start;
	size_t		len;

	i = 0;
	p = s;
	while (*p && i < w)
	{
		while (*p == c)
			p++;
		if (!*p)
			break ;
		start = p;
		len = 0;
		while (*p && *p != c)
			p += (len++, 1);
		arr[i++] = word_set(start, len);
		if (!arr[i - 1])
			return (ft_free(arr), NULL);
	}
	arr[i] = NULL;
	return (arr);
}

static size_t	word_count(const char *s, char c)
{
	size_t		count;
	int			wording;

	if (!s)
		return (0);
	count = 0;
	wording = 0;
	while (*s)
	{
		if (*s == c)
			wording = 0;
		else if (!wording)
		{
			wording = 1;
			count++;
		}
		s++;
	}
	return (count);
}

static void	ft_free(char **arr)
{
	size_t	i;

	i = 0;
	if (!arr)
		return ;
	while (arr[i])
	{
		free(arr[i]);
		i++;
	}
	free(arr);
}

static char	*word_set(const char *start, size_t len)
{
	char	*y;
	size_t	i;

	i = 0;
	y = (char *)malloc(len +1);
	if (!y)
		return (NULL);
	while (i < len)
	{
		y[i] = start[i];
		i++;
	}
	y[i] = '\0';
	return (y);
}
