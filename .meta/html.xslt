<?xml version="1.0"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns="http://www.w3.org/1999/xhtml" xmlns:svg="http://www.w3.org/2000/svg">

<xsl:output method="xml" indent="yes"
        doctype-public="-//W3C//DTD XHTML 1.0 Strict//EN"
        doctype-system="http://www.w3.org/TR/xhtml1/DTD/xhtml1-strict.dtd"/>


<xsl:template match="/">
  <html xmlns="http://www.w3.org/1999/xhtml" xml:lang="ru" lang="ru">
  <head>
    <meta http-equiv="Content-Type" content="text/html; charset=UTF-8" />
    <title>test1</title>
    <style type="text/css">
      .work_needed{ background: DarkOrange;}
      .ai-translation {
        border: 1px dashed #b68b46;
        background-color: #fffaf0;
        padding: 0.75em 1em;
        margin: 0.75em 0;
        border-radius: 4px;
      }
      .ai-translation-label {
        display: block;
        color: #7b561d;
        font-size: 0.75em;
        font-weight: bold;
        margin-bottom: 0.5em;
      }
      /*.link_needed{ background: red;}
      .term {text-decoration: underline;}
      .comment {font-size: small;
                font-style: italic;}*/
      .summary {font-style: italic;}
      .posuk_p p{display: inline}
      .makshan{
        background-color: #ff6666;
      }
      .tarzan{
        background-color: #66ff66;
      }
      .halacha{
        text-decoration: underline;
        font-weight: bold;
      }
      .NaN{background-color: black}
      .Red{background-color: red}
      .Red a{color: wheat;}
      .Green{background-color: green}
      .Yellow{background-color: yellow}
      .FireBrick{background-color: FireBrick}
      .Lightgreen{background-color: lightgreen}
      .Indigo{background-color: indigo; color: white}
      table{border: 1px black solid}
      td.halakha-no{background-color:rgba(239,68,68,.15)}
      td.halakha-exception{background-color:rgba(134,239,172,.33)}
      td.halakha-partial-dispute{background-color:rgba(234,179,8,.27)}
      td.halakha-dispute{background-color:rgba(182,92,69,.40)}
      td, th {
        border-left: 1px solid #999;
        border-top: 1px solid #999;
        }
      .diagonal-split {
        position: relative;
        min-width: 150px;
        height: 80px;
        background: linear-gradient(
          to top right,
          transparent 49.5%,
          #000 50%,
          transparent 50.5%
        );
      }

      .top-right {
        position: absolute;
        top: 5px;
        right: 5px;
        text-align: right;
        width: 45%;
      }

      .bottom-left {
        position: absolute;
        bottom: 5px;
        left: 5px;
        width: 45%;
      }
      .img-container{display: flow-root}
      .img-title{font-style: italic}
      svg{
        width: 100%;
        height: 100%;
        display: block;
      }
      .svg-container{
        width: 100%;
        height: 100vh; /* Занимает всю высоту экрана */
        overflow: auto; /* Добавляет скролл при зуме */
        position: relative;
  
      }
      .switch{
        width: 100%;
        display: flex;
        justify-content: space-evenly;
        
      }
      .switch-item{
        color: blue;
        text-decoration: underline;
        cursor: pointer;
      }
      .switch-item.active { font-weight: bold; text-decoration: none; }
      .source-event[hidden], tr[hidden] { display: none !important; }
      .source-switch-group > .switch { margin: 0.75em 0; }
      .source-switch-group .switch-item { margin: 0 0.4em; }
      .source-choice-input { position:absolute; opacity:0; width:1px; height:1px; }
      .source-switch-controls { margin: 0.75em 0; }
      .source-switch-row { display:flex; flex-wrap:wrap; gap:0.35em; align-items:center; margin:0.35em 0; }
      .source-row-title { display:inline-block; min-width:7em; font-weight:bold; }
      .source-switch-label { border:1px solid #aaa; border-radius:4px; padding:0.3em 0.5em; cursor:pointer; }
      .source-switch-label:focus-visible { outline:2px solid #222; }
      .source-block { border-left:3px solid #999; margin:0.6em 0; padding:0.35em 0.85em; }
      .source-block h5 { margin:0.25em 0 0.5em; }
      .source-toggle { position: absolute; opacity: 0; width: 1px; height: 1px; }
      .source-switch-native { justify-content: flex-start; align-items: center; }
      .source-switch-native label { display: inline-block; padding: 0.35em 0.6em; border: 1px solid #999; border-radius: 4px; }
      .source-reset { display: none !important; }
      .source-toggle:checked ~ .source-switch-native .source-reset { display: inline-block !important; }
      .source-toggle:checked ~ .source-switch-native .source-choice { font-weight: bold; background: #e6f5e6; }
      /*tr.sefard th:first-child {position: relative}
      tr.sefard th:first-child::after{
        position: absolute;
        content: ''; /* Обязательно: пустой контент */
        display: inline-block;
        top:0; left:0;
        background-image: url('/static/img/uberachta/sefard.png');
        width: 20px;
        height: 20px;
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        }
      */
      tr.sefard {color: red}
      tr.sefard.ashkenaz th:first-child{
        background: repeating-linear-gradient(
          45deg,
          #ffeb3b,
          #ffeb3b 10px,
          transparent 10px,
          transparent 20px
        ),
        repeating-linear-gradient(
          -45deg,
          lightblue,
          lightblue 10px,
          transparent 10px,
          transparent 20px
        );
      }
      tr.sefard th:first-child{
        background: repeating-linear-gradient(
          45deg,
          #ffeb3b,
          #ffeb3b 10px,
          transparent 10px,
          transparent 20px
        );
      }
      tr.ashkenaz th:first-child{
        background: repeating-linear-gradient(
          -45deg,
          lightblue,
          lightblue 10px,
          transparent 10px,
          transparent 20px
        );
      }      
      /*tr.ashkenaz th:first-child {position: relative}
      tr.ashkenaz th:first-child::after{
        position: absolute;
        content: ''; /* Обязательно: пустой контент */
        display: inline-block;
        top:0; left:0;
        background-image: url('/static/img/uberachta/ashkenaz.png');
        width: 20px;
        height: 20px;
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
      }*/
    </style>
  </head>
  <body>
    <script type="text/javascript">
      <xsl:text><![CDATA[
(function () {
  function each(nodes, callback) {
    Array.prototype.forEach.call(nodes, callback);
  }
  function markSelected(bar, value) {
    each(bar.querySelectorAll('[switch-value]'), function (item) {
      var isActive = item.getAttribute('switch-value') === value;
      item.classList.toggle('active', isActive);
      item.setAttribute('aria-pressed', isActive ? 'true' : 'false');
    });
  }
  window.set_switch = function (button, event) {
    if (event) event.preventDefault();
    var bar = button.parentNode;
    var value = button.getAttribute('switch-value');
    if (!bar || !value) return;
    if (bar.getAttribute('data-switch-kind') === 'source') {
      var group = bar.parentNode;
      if (!group || !group.classList.contains('source-switch-group')) return;
      each(group.querySelectorAll('.source-event'), function (item) {
        var sources = (item.getAttribute('data-source') || '').split(/[\s,]+/);
        item.hidden = sources.indexOf(value) === -1;
      });
    } else {
      var table = bar.nextElementSibling;
      if (!table || table.tagName.toLowerCase() !== 'table') return;
      var keys = Array.prototype.map.call(
        bar.querySelectorAll('[switch-value]'),
        function (item) { return item.getAttribute('switch-value'); }
      );
      each(table.rows, function (row) {
        var classified = keys.some(function (key) { return row.classList.contains(key); });
        row.hidden = classified ? !row.classList.contains(value) : false;
      });
    }
    markSelected(bar, value);
  };
  window.clear_switch = function (button, event) {
    if (event) event.preventDefault();
    var bar = button.parentNode;
    if (!bar) return;
    if (bar.getAttribute('data-switch-kind') === 'source') {
      var group = bar.parentNode;
      if (!group) return;
      each(group.querySelectorAll('.source-event'), function (item) {
        item.hidden = false;
      });
    } else {
      var table = bar.nextElementSibling;
      if (!table || table.tagName.toLowerCase() !== 'table') return;
      each(table.rows, function (row) { row.hidden = false; });
    }
    markSelected(bar, null);
  };
})();
      ]]></xsl:text>
    </script>
    <xsl:apply-templates/>
  </body>
</html>
</xsl:template>

    <!-- Native CSS filtering: two rows share the same checked inputs.
         It works even if scripts in the XSLT-generated HTML are inert. -->
    <xsl:template name="source-controls">
      <xsl:param name="rest"/>
      <xsl:param name="group-id"/>
      <xsl:param name="mode"/>
      <xsl:variable name="value" select="normalize-space(substring-before(concat($rest, ','), ','))"/>
      <xsl:if test="string-length($value) &gt; 0">
        <xsl:variable name="input-id" select="concat($group-id, '-', $value)"/>
        <xsl:choose>
          <xsl:when test="$mode = 'inputs'">
            <input type="checkbox" class="source-choice-input" checked="checked">
              <xsl:attribute name="id"><xsl:value-of select="$input-id"/></xsl:attribute>
              <xsl:attribute name="aria-label"><xsl:value-of select="$value"/></xsl:attribute>
            </input>
          </xsl:when>
          <xsl:when test="$mode = 'css'">
            <xsl:text>#</xsl:text><xsl:value-of select="$input-id"/>
            <xsl:text>:not(:checked) ~ .source-switch-content .source-block[data-source~="</xsl:text>
            <xsl:value-of select="$value"/><xsl:text>"] { display:none !important; } </xsl:text>
            <xsl:text>#</xsl:text><xsl:value-of select="$input-id"/>
            <xsl:text>:not(:checked) ~ .source-switch-content .source-event[data-source="</xsl:text>
            <xsl:value-of select="$value"/><xsl:text>"] { display:none !important; } </xsl:text>
            <xsl:text>#</xsl:text><xsl:value-of select="$input-id"/>
            <xsl:text>:checked ~ .source-switch-controls .source-row-show label[for="</xsl:text>
            <xsl:value-of select="$input-id"/><xsl:text>"] { background:#d9ead3; border-color:#407b43; font-weight:bold; } </xsl:text>
            <xsl:text>#</xsl:text><xsl:value-of select="$input-id"/>
            <xsl:text>:not(:checked) ~ .source-switch-controls .source-row-hide label[for="</xsl:text>
            <xsl:value-of select="$input-id"/><xsl:text>"] { background:#f5cccc; border-color:#b54f4f; font-weight:bold; } </xsl:text>
          </xsl:when>
          <xsl:otherwise>
            <label class="source-switch-label">
              <xsl:attribute name="for"><xsl:value-of select="$input-id"/></xsl:attribute>
              <xsl:call-template name="switch-label">
                <xsl:with-param name="key" select="$value"/>
              </xsl:call-template>
            </label>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:if>
      <xsl:if test="contains($rest, ',')">
        <xsl:call-template name="source-controls">
          <xsl:with-param name="rest" select="substring-after($rest, ',')"/>
          <xsl:with-param name="group-id" select="$group-id"/>
          <xsl:with-param name="mode" select="$mode"/>
        </xsl:call-template>
      </xsl:if>
    </xsl:template>

    <xsl:template match="content[switch[@sources]]">
      <xsl:variable name="sources" select="switch[1]/@sources"/>
      <xsl:variable name="group-id" select="concat('source-filter-', generate-id())"/>
      <div class="source-switch-group">
        <xsl:call-template name="source-controls">
          <xsl:with-param name="rest" select="$sources"/>
          <xsl:with-param name="group-id" select="$group-id"/>
          <xsl:with-param name="mode" select="'inputs'"/>
        </xsl:call-template>
        <style type="text/css">
          <xsl:call-template name="source-controls">
            <xsl:with-param name="rest" select="$sources"/>
            <xsl:with-param name="group-id" select="$group-id"/>
            <xsl:with-param name="mode" select="'css'"/>
          </xsl:call-template>
        </style>
        <div class="source-switch-controls">
          <div class="source-switch-row source-row-show">
            <span class="source-row-title">Показывать</span>
            <xsl:call-template name="source-controls">
              <xsl:with-param name="rest" select="$sources"/>
              <xsl:with-param name="group-id" select="$group-id"/>
              <xsl:with-param name="mode" select="'show'"/>
            </xsl:call-template>
          </div>
          <div class="source-switch-row source-row-hide">
            <span class="source-row-title">Исключить</span>
            <xsl:call-template name="source-controls">
              <xsl:with-param name="rest" select="$sources"/>
              <xsl:with-param name="group-id" select="$group-id"/>
              <xsl:with-param name="mode" select="'hide'"/>
            </xsl:call-template>
          </div>
        </div>
        <div class="source-switch-content">
          <xsl:apply-templates select="node()[not(self::switch)]"/>
        </div>
      </div>
    </xsl:template>
    <xsl:template match="switch"/>

    <xsl:template match="source_block">
      <section class="source-block">
        <xsl:attribute name="data-source"><xsl:value-of select="translate(@source, ',', ' ')"/></xsl:attribute>
        <xsl:if test="@label"><h5><xsl:value-of select="@label"/></h5></xsl:if>
        <xsl:apply-templates/>
      </section>
    </xsl:template>

    <xsl:template match="header[@type='part']">
        <h2>Часть <xsl:value-of select="@number"/>: <xsl:value-of select="@verbouse_name"/></h2>
		<xsl:apply-templates />
    </xsl:template>

    <xsl:template match="header[@type='gate']">
        <h2>Врата <xsl:value-of select="@number"/>: <xsl:value-of select="@verbouse_name"/></h2>
		<xsl:apply-templates />
    </xsl:template>

    <xsl:template match="header[@type='chapter']">
        <h2>Глава <xsl:value-of select="@number"/>: 
			<xsl:choose>
				<xsl:when test="@verbouse_name">
					<xsl:value-of select="@verbouse_name"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="@name"/>
				</xsl:otherwise>
			</xsl:choose>	
		</h2>
        <xsl:choose>
          <xsl:when test="@switch">
            <div class="source-switch-group">
              <div class="switch" data-switch-kind="source">
                <xsl:call-template name="split-string">
                  <xsl:with-param name="text" select="@switch"/>
                </xsl:call-template>
              </div>
              <div class="source-switch-content"><xsl:apply-templates /></div>
            </div>
          </xsl:when>
          <xsl:otherwise><xsl:apply-templates /></xsl:otherwise>
        </xsl:choose>
    </xsl:template>
    
    <xsl:template match="header[@type='sub_chapter']">
        <h2>Раздел <xsl:value-of select="@number"/>: 
			<xsl:choose>
				<xsl:when test="@verbouse_name">
					<xsl:value-of select="@verbouse_name"/>
				</xsl:when>
				<xsl:otherwise>
					<xsl:value-of select="@name"/>
				</xsl:otherwise>
			</xsl:choose>	
		</h2>
		<xsl:apply-templates />
    </xsl:template>

    <xsl:template match="page">
        <h4>стр. <xsl:value-of select="@name"/></h4>
		<xsl:apply-templates/>
    </xsl:template>

    <xsl:template match="header[@type='letter']">
        <h4><xsl:value-of select="@name"/></h4>
        <p>
            <xsl:apply-templates />
        </p>
    </xsl:template>
	<!--  -->
    <xsl:template match="header[@type='posuk']">
        <p><strong><xsl:value-of select="@name"/></strong>
            <xsl:apply-templates />
        </p>
    </xsl:template>
	
    <xsl:template match="header[@type='siman']">
		<a>
			<xsl:attribute name='name'><xsl:value-of select="generate-id()"/></xsl:attribute>
			<h3 data-type='header'>
				<xsl:attribute name='data-level'><xsl:value-of select="@level" /></xsl:attribute>
				<xsl:value-of select="@name"/>: <xsl:value-of select="@verbouse_name"/>
			</h3>	
		</a>
		<xsl:apply-templates />
    </xsl:template>
    <!-- Entire seif is filtered, including its heading and quoted source. -->
    <xsl:template match="header[@type='seif'][ancestor::header[@switch] or ancestor::content[switch[@sources]]]" priority="2">
      <div class="source-event">
        <xsl:if test="@source">
          <xsl:attribute name="data-source"><xsl:value-of select="@source"/></xsl:attribute>
        </xsl:if>
        <a>
          <xsl:attribute name="name"><xsl:value-of select="generate-id()"/></xsl:attribute>
          <h4 data-type="header">
            <xsl:attribute name="data-level"><xsl:value-of select="@level"/></xsl:attribute>
            <xsl:value-of select="@name"/>: <xsl:value-of select="@verbouse_name"/>
          </h4>
        </a>
        <xsl:apply-templates/>
      </div>
    </xsl:template>
    <xsl:template match="header[@type='seif']">
		<a>
			<xsl:attribute name='name'><xsl:value-of select="generate-id()"/></xsl:attribute>
			<h4 data-type='header'>
				<xsl:attribute name='data-level'><xsl:value-of select="@level" /></xsl:attribute>
				<xsl:value-of select="@name"/>: <xsl:value-of select="@verbouse_name"/>
			</h4>
		</a>
		<xsl:apply-templates />
    </xsl:template>
    <xsl:template match="header[@type='siman_katan']">
		<a>
			<xsl:attribute name='name'><xsl:value-of select="generate-id()"/></xsl:attribute>
			<h5 data-type='header'>
				<xsl:attribute name='data-level'><xsl:value-of select="@level" /></xsl:attribute>
				<xsl:value-of select="@name"/>: <xsl:value-of select="@verbouse_name"/>
			</h5>
		</a>
		<xsl:apply-templates />
    </xsl:template>
	
    <xsl:template match="summary">
        <h3><xsl:value-of select="@type"/></h3>
		<div class='summary'>
			<xsl:apply-templates />
		</div>
    </xsl:template>

    <xsl:template match="link_needed">
        <span class="link_needed">
            <xsl:attribute name="title">
                <xsl:choose>
                    <xsl:when test="@reason"><xsl:value-of select="@reason"/></xsl:when>
                    <xsl:otherwise>нужно проставить ссылки</xsl:otherwise>
                </xsl:choose>
            </xsl:attribute>
            <xsl:apply-templates/>
        </span>
    </xsl:template>

    <xsl:template match="work_needed">
      <xsl:choose>
        <xsl:when test="@reason">
          <span class="work_needed">
            <xsl:attribute name='title'><xsl:value-of select="@reason" /></xsl:attribute>
            <xsl:apply-templates/>
          </span>
        </xsl:when>
        <xsl:otherwise>
          <span class="work_needed" title="Нужно доработать текст">
            <xsl:apply-templates/>
          </span>
        </xsl:otherwise>
      </xsl:choose>
    </xsl:template>

    <xsl:template match="term">
        <span class="term">
			<xsl:if test="@name">
				<xsl:attribute name='name'><xsl:value-of select="@name" /></xsl:attribute>
			</xsl:if>
            <xsl:apply-templates/>
        </span>
    </xsl:template>
    <xsl:template match="halacha">
        <p class="halacha">
            <xsl:apply-templates/>
        </p>
    </xsl:template>
    <xsl:template match="makshan">
        <div class="makshan">
            <xsl:apply-templates/>
        </div>
    </xsl:template>
    <xsl:template match="tarzan">
        <div class="tarzan">
            <xsl:apply-templates/>
        </div>
    </xsl:template>
	

    <xsl:template match="p">
		<xsl:variable name="padding_base" select="20" />
		<xsl:variable name="level" select="@offset" />
		<xsl:variable name="padding_value" select="$level * $padding_base" />
        <p>
            <xsl:if test="@id"><xsl:attribute name="id"><xsl:value-of select="@id"/></xsl:attribute></xsl:if>
			<xsl:if test="@offset">
				<xsl:attribute name='style'><xsl:value-of select="concat('padding-left: ',$padding_value,'px;')" /></xsl:attribute>
			</xsl:if>
			<xsl:if test="@work_needed">
				<xsl:attribute name='class'>work_needed</xsl:attribute>
			</xsl:if>
            <xsl:if test="ancestor::daf"><span style="float: right; color: #888; font-size: 0.75em; margin-left: 0.6em;"><xsl:number level="any" count="p|p-ai" from="daf"/></span></xsl:if>
            <xsl:apply-templates/>
        </p>
    </xsl:template>
	
    <!-- Unreviewed automatic translation: one clearly marked box per paragraph. -->
    <xsl:template match="p-ai">
        <p class="ai-translation">
            <xsl:if test="@id">
                <xsl:attribute name="id"><xsl:value-of select="@id"/></xsl:attribute>
            </xsl:if>
            <xsl:if test="ancestor::daf"><span style="float: right; color: #888; font-size: 0.75em; margin-left: 0.6em;"><xsl:number level="any" count="p|p-ai" from="daf"/></span></xsl:if>
            <span class="ai-translation-label">Автоматический перевод · не проверен<xsl:if test="not(ancestor::daf)"><xsl:text> · абзац №</xsl:text><xsl:number level="any" count="p|p-ai" from="daf|header[@type='chapter']"/><xsl:if test="@id"><xsl:text> · </xsl:text><a href="#{@id}"><xsl:text>#</xsl:text><xsl:value-of select="@id"/></a></xsl:if></xsl:if></span>
            <xsl:apply-templates/>
        </p>
    </xsl:template>

    <xsl:template match="quoted_text">
        <p class='quote'>
            <xsl:apply-templates/>
        </p>
    </xsl:template>

	
    <xsl:template match="sha">
        <strong>
            <xsl:apply-templates/>
        </strong>
    </xsl:template>
    
    <xsl:template match="mishna">
        <strong>
            <xsl:apply-templates/>
        </strong>
    </xsl:template>
    
    <xsl:template match="img">
      <div class='img-container'>
        <xsl:copy-of select="."/>
      </div>
      <div class='img-title'>
        Рис. <xsl:number 
            level="any" 
            count="img|svg:svg" 
            format="1." 
            letter-value="traditional"/>: <xsl:value-of select="@alt" />
      </div>
    </xsl:template>
    
    <!-- Вроде не нужно -->
    <!-- <xsl:template match="div"> -->
      <!-- <div class='svg-container'> -->
        <!-- <xsl:copy-of select="."/> -->
      <!-- </div> -->
    <!-- </xsl:template> -->
    
    <xsl:template match="div">
      <div>
        <xsl:copy-of select="."/>
      </div>
    </xsl:template>
    
    <xsl:template match="svg:*">
      <div>
        <xsl:attribute name='style'><xsl:value-of select="concat('height: ',@height,'px;')" /></xsl:attribute>
        <xsl:copy>
          <xsl:copy-of select="."/>
        </xsl:copy>
      </div>
      <div class='img-title'>
        Рис. <xsl:number 
            level="any" 
            count="img|svg:svg" 
            format="1." 
            letter-value="traditional"/>: <xsl:value-of select="@alt" />
      </div>

    </xsl:template>
    
    
    <xsl:template match="ol">
      <ol>
        <xsl:copy-of select="@*"/>
        <xsl:apply-templates/>
      </ol>
    </xsl:template>
    <xsl:template match="ul">
        <ul>
            <xsl:apply-templates/>
        </ul>
    </xsl:template>
    <xsl:template match="li">
        <li>
            <xsl:apply-templates/>
        </li>
    </xsl:template>

  <xsl:template match="comment">
    <xsl:variable name="comment_number">
      <xsl:number level="any" count="comment"/>
    </xsl:variable>
    <span class="comment"><xsl:attribute name='title'><xsl:value-of select="$comment_number"/></xsl:attribute>
      <sup>
        <xsl:attribute name='id'><xsl:value-of select="concat('sup',$comment_number)"/></xsl:attribute>
        <strong>
          <xsl:value-of select="$comment_number"/>
        </strong>
      </sup>
      <span class='comment_text'>
        <xsl:if test="$comment_number">
          <xsl:attribute name='id'><xsl:value-of select="concat('comment',$comment_number)"/></xsl:attribute>
        </xsl:if>
        <xsl:apply-templates/>
      </span>
    </span>
  </xsl:template>

    <xsl:template match="strong">
        <strong>
            <xsl:apply-templates/>
        </strong>
    </xsl:template>
    <xsl:template match="s">
        <s>
            <xsl:apply-templates/>
        </s>
    </xsl:template>

    <xsl:template match="possible_comment">
        <span class="possible_comment">
            <xsl:apply-templates/>
        </span>
    </xsl:template>


    <xsl:template match="comment_needed">

        <span class="comment_needed" >

            <xsl:apply-templates/>
        </span>
        <span class="comment_needed_reason"><xsl:value-of select='@reason'/></span>
    </xsl:template>

    <xsl:template match="link">
        <xsl:copy-of select=".">
        </xsl:copy-of>

    </xsl:template>
    <xsl:template match="a">
        <xsl:copy-of select=".">
        </xsl:copy-of>

    </xsl:template>
    
    <xsl:template match="sup">
        <xsl:copy-of select=".">
        </xsl:copy-of>
    </xsl:template>
    
    
    
    <!-- Рекурсивный шаблон для разделения строки -->
    <xsl:template name="switch-label">
      <xsl:param name="key"/>
      <xsl:choose>
        <xsl:when test="$key = 'seder_hadorot'">Седер аДорот</xsl:when>
        <xsl:when test="$key = 'seder_olam'">Седер Олам</xsl:when>
        <xsl:when test="$key = 'yerushalmi'">Иерусалимский Талмуд</xsl:when>
        <xsl:when test="$key = 'external_source'">Внешние источники</xsl:when>
        <xsl:otherwise><xsl:value-of select="$key"/></xsl:otherwise>
      </xsl:choose>
    </xsl:template>

    <xsl:template name="split-string">
        <xsl:param name="text"/>
        <xsl:param name="delimiter" select="','"/>

        <xsl:choose>
            <!-- Если в строке есть разделитель -->
            <xsl:when test="contains($text, $delimiter)">
                <!-- Выводим первый элемент -->
                <span class='switch-item' onclick="set_switch(this, event)">
                  <xsl:attribute name='switch-value'>
                    <xsl:value-of select="substring-before($text, $delimiter)"/>
                  </xsl:attribute>
                  <xsl:call-template name="switch-label"><xsl:with-param name="key" select="substring-before($text, $delimiter)"/></xsl:call-template>
                </span>
                <!-- Рекурсивно обрабатываем оставшуюся часть -->
                <xsl:call-template name="split-string">
                    <xsl:with-param name="text"
                        select="substring-after($text, $delimiter)"/>
                    <xsl:with-param name="delimiter" select="$delimiter"/>
                </xsl:call-template>
            </xsl:when>
            <!-- Если разделителя нет — выводим оставшуюся строку -->
            <xsl:otherwise>
                <span class='switch-item' onclick="set_switch(this, event)">
                  <xsl:attribute name='switch-value'>
                    <xsl:value-of select="$text"/>
                  </xsl:attribute>
                  <xsl:call-template name="switch-label"><xsl:with-param name="key" select="$text"/></xsl:call-template>
                </span>
                <span class='switch-item' onclick="clear_switch(this, event)">X</span>
            </xsl:otherwise>
        </xsl:choose>
    </xsl:template>
    
    <xsl:template match="table">
      <!-- Вызываем шаблон разделения для атрибута switch -->
      <xsl:if test="@switch">
        <div class='switch'>
        <xsl:call-template name="split-string">
          <xsl:with-param name="text" select="@switch"/>
        </xsl:call-template>
        </div>
      </xsl:if>
      <xsl:copy>
        <!-- Копируем атрибуты и пространства имен -->
        <!-- <xsl:apply-templates select="@*"/> -->
        
        <!-- Обрабатываем содержимое таблицы -->
        <xsl:apply-templates select="*|text()"/>
      </xsl:copy>
      <div class='img-title'>
        Таб. <xsl:number 
            level="any" 
            count="table" 
            format="1." 
            letter-value="traditional"/>: <xsl:value-of select="@alt" />
      </div>


    </xsl:template>
    <xsl:template match="tr">
      <tr>
        <xsl:copy-of select="@*"/>
        <xsl:apply-templates/>
      </tr>
    </xsl:template>
    <xsl:template match="th">
      <th>
        <xsl:copy-of select="@*"/>
        <xsl:apply-templates/>
      </th>
    </xsl:template>
    <xsl:template match="td">
      <td>
        <xsl:copy-of select="@*"/>
        <xsl:apply-templates/>
      </td>
    </xsl:template>


    <xsl:template match="quote">
		<div class="quote">
			<!-- <xsl:copy-of select="."> -->
			<!-- </xsl:copy-of> -->
			<xsl:apply-templates/>
		</div>
    </xsl:template>
    
    <xsl:template match="spoiler">
		<div class="spoiler">
			<xsl:apply-templates/>
		</div>
    </xsl:template>

    <xsl:template match="external_link">
        <a target='_blank' ><xsl:attribute name='href'><xsl:value-of select="@url"/></xsl:attribute><xsl:value-of select="@name"/></a>
    </xsl:template>
	

    <!-- Машиночитаемые данные хронологии должны остаться только в XML, без HTML/Markdown-вывода. -->
    <xsl:template match="chronology_data" priority="20"/>
    <!-- Semantic stand-off annotations must never reach reader-facing HTML. -->
    <xsl:template match="semantic_data" priority="20"/>

</xsl:stylesheet>
